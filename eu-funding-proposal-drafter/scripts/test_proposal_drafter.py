import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_proposal_drafter as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-proposal-drafter.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2027-03-10"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano fatti o sezioni da confermare"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def fatto(s, iid):
    return next(x for x in s["fatti"] if x["id"] == iid)


def frase(s, iid):
    return next(x for x in s["bozze"][0]["frasi"] if x["id"] == iid)


def missing():
    return {"value": None, "status": "MANCANTE", "note": None, "examined": False, "source_ref": None,
            "data_fonte": None, "fonti": []}


def unpasted(s):
    for f in s["fonti_da_consultare"]:
        f.update(status="PROPOSTA", examined=False, testo_incollato=False, source_ref=None, data_fonte=None,
                 riferimento_fonte=None, note="indicata dall'utente e non incollata")
    return s


class Base(unittest.TestCase):
    def assertRejected(self, s, fragment):
        e = vv.validate(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(vv.validate(s), [])


class ProposalDrafter(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_marking_is_fixed(self):
        s = base(); s["bozze"][0]["marcatura"] = "bozza definitiva"
        self.assertRejected(s, "marcatura obbligatoria e fissa")

    def test_every_sentence_traced_to_known_fact(self):
        s = base(); frase(s, "s2")["fatti_ids"] = []
        self.assertRejected(s, "fatti_ids")
        s = base(); frase(s, "s2")["fatti_ids"] = ["k99"]
        self.assertRejected(s, "non è l'id")
        s = base(); f = fatto(s, "k2")
        f.update(status="DA_CONFERMARE", contenuto=None, note="l'utente non ha confermato l'obiettivo")
        partial(s)
        self.assertRejected(s, "si regge solo su fatti DICHIARATO o VERIFICATO")
        # Ammessa: la frase che rinvia al fatto di primo livello noto.
        s = base(); s["bozze"][0]["frasi"].append({"id": "s4", "testo": "La proposta risponde al topic EXMP-2027-02-05.",
                                                   "fatti_ids": ["opportunita"]})
        self.assertValid(s)

    def test_numbers_only_from_linked_facts(self):
        s = base(); frase(s, "s3")["testo"] = "Il progetto prevede sensori di pressione su 60 km di rete."
        self.assertRejected(s, "numeri non presenti nei fatti collegati")
        s = base(); fatto(s, "k3")["contenuto"] = "installazione di sensori di pressione su 60 km di rete"
        self.assertRejected(s, "non compaiono nella citazione")
        s = base(); fatto(s, "k1")["contenuto"] = "perdite pari al 45% dell'acqua immessa"
        self.assertRejected(s, "non compaiono nel testo letto")

    def test_no_invented_commitments_or_effects(self):
        s = base(); frase(s, "s2")["testo"] = "Il consorzio si impegna a ridurre le perdite nelle reti del distretto."
        self.assertRejected(s, "impegno, obbligo o garanzia")
        s = base(); frase(s, "s2")["testo"] = "Il progetto ridurrà le perdite nelle reti del distretto."
        self.assertRejected(s, "effetto futuro")
        # Ammesso se il fatto collegato lo dichiara con le parole dell'utente.
        s = base(); f = fatto(s, "k2")
        f.update(contenuto="il progetto ridurrà le perdite nelle reti", note=f"{NOTE}: «il progetto ridurrà le perdite nelle reti»")
        frase(s, "s2")["testo"] = "Il progetto ridurrà le perdite nelle reti del distretto."
        self.assertValid(s)

    def test_present_effect_needs_linked_fact(self):
        """Seconda prova cieca, Tema 6: un effetto al presente («dimezza», «riduce», «aumenta», «elimina») nel testo è
        ammesso solo se sta nel fatto collegato (per esempio la dichiarazione del partner riferita dall'utente)."""
        for verb in ("dimezza", "riduce", "elimina", "aumenta"):
            s = base(); frase(s, "s2")["testo"] = f"Il sistema {verb} le perdite nelle reti del distretto."
            self.assertRejected(s, "effetto futuro o presente")
        s = base(); f = fatto(s, "k2")
        f.update(contenuto="il sistema dimezza le perdite, secondo il partner",
                 note=f"{NOTE}: «il partner dice che il sistema dimezza le perdite»")
        frase(s, "s2")["testo"] = "Secondo il partner, il sistema dimezza le perdite nelle reti del distretto."
        self.assertValid(s)

    def test_no_promises_quality_readiness_or_sending(self):
        for text in ("La proposta sarà finanziata.", "Testo eccellente e convincente.",
                     "La proposta passerà la valutazione.", "La bozza è pronta per l'invio.",
                     "La proposta è stata inviata sul portale."):
            s = base(); frase(s, "s2")["testo"] = text
            self.assertRejected(s, "formula di conclusione")
        s = base(); s["bozze"][0]["punteggio_previsto"] = 4
        self.assertRejected(s, "campo")
        s = base(); frase(s, "s2")["testo"] = "Il coordinamento è affidato al dott. Rossi."
        self.assertRejected(s, "dato personale")

    def test_section_read_needs_model(self):
        s = base(); s["bozze"][0]["fonti_ids"] = []
        self.assertRejected(s, "sezione VERIFICATO")
        s = base(); b = s["bozze"][0]
        b.update(status="DICHIARATO", examined=False, fonti_ids=[], riferimento_fonte=None, source_ref=None, data_fonte=None,
                 note=f"{NOTE}: «scrivimi la sezione 1.1 sugli obiettivi»")
        self.assertValid(s)
        b["riferimento_fonte"] = "sezione 1.1 del modello"
        self.assertRejected(s, "riferimento_fonte solo per una sezione letta")

    def test_conflict_single_form(self):
        s = base(); f = fatto(s, "k1")
        s["documenti"].append({"id": "d2", "categoria": "bozza_o_scheda_di_progetto", "descrizione": "scheda di progetto",
                               "fornito": True, "status": "VERIFICATO", "note": "documento incollato dall'utente ed esaminato",
                               "examined": True, "source_ref": "scheda di progetto incollata dall'utente, versione del 2027-02-01, sezione 1",
                               "data_fonte": "2027-02-01", "fonti": []})
        f.update(status="CONFLITTO_FONTI", note="lo studio e la scheda riportano valori diversi", contenuto=None,
                 testo_letto=None, data_fonte=None, documenti_ids=["d1", "d2"],
                 source_ref="studio del 2026-10-15, sezione 2; scheda del 2027-02-01, sezione 1",
                 fonti=[{"source_ref": "studio del 2026-10-15, sezione 2", "examined": True, "data_fonte": "2026-10-15",
                         "riportato": "perdite pari al 30%"},
                        {"source_ref": "scheda del 2027-02-01, sezione 1", "examined": True, "data_fonte": "2027-02-01",
                         "riportato": "perdite di circa il 25%"}])
        s["bozze"][0]["frasi"] = [x for x in s["bozze"][0]["frasi"] if x["id"] != "s1"]
        partial(s, "dato sulle perdite in conflitto fra studio e scheda")
        s["questions"] = [{"id": "q1", "text": "Quale testo fa fede per le perdite del distretto?", "resolves": "k1"}]
        self.assertValid(s)

    def test_not_applicable_fact(self):
        s = base(); f = fatto(s, "k4")
        f.update(status="NON_APPLICABILE", contenuto=None, note="l'utente dichiara nel messaggio: «la piattaforma la togliamo»")
        frase(s, "s3").update(testo="Il progetto prevede l'installazione di sensori di pressione su 40 km di rete.",
                              fatti_ids=["k3"])
        self.assertValid(s)

    def test_missing_section_blocks(self):
        s = unpasted(base()); s["bozze"] = []; s["documenti"] = []
        s["fatti"] = [x for x in s["fatti"] if x["status"] == "DICHIARATO"]
        s["sezioni"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "sezione da redigere non indicata"
        s["questions"] = [{"id": "q1", "text": "Quale sezione deve coprire la scheda?", "resolves": "sezioni"}]
        self.assertValid(s)
        s["bozze"] = base()["bozze"]; s["bozze"][0].update(status="DICHIARATO", examined=False, fonti_ids=[],
                                                           riferimento_fonte=None, source_ref=None, data_fonte=None,
                                                           note=f"{NOTE}: «la sezione sugli obiettivi»")
        s["bozze"][0]["frasi"] = [x for x in s["bozze"][0]["frasi"] if x["id"] != "s1"]
        self.assertRejected(s, "nella scheda bloccata non si scrive alcuna bozza")

    def test_no_facts_blocks(self):
        s = unpasted(base()); s["bozze"] = []; s["documenti"] = []; s["fatti"] = []
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "nessun fatto su cui costruire la bozza"
        s["questions"] = [{"id": "q1", "text": "Quali fatti sul progetto può indicare per la sezione 1.1?",
                           "resolves": "fatti"}]
        self.assertValid(s)
        s["outcome"], s["outcome_reason"] = "PARZIALE", "nessun fatto su cui costruire la bozza"
        self.assertRejected(s, "BLOCCATO_DA_DATI")


if __name__ == "__main__":
    unittest.main()
