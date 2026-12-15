import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_eligibility_checker as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-eligibility-checker.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2027-06-10"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano voci da leggere nei testi"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def item(s, coll, iid):
    return next(x for x in s[coll] if x["id"] == iid)


def declared(it, **kw):
    it.update(status="DICHIARATO", note=NOTE, examined=False, source_ref=None, data_fonte=None, testo_letto=None,
              riferimento_fonte=None, fonti_ids=[], documenti_ids=[], fonti=[])
    it.update(kw)
    return it


def unpasted(s, keep_na=True):
    """Tutte le fonti come PROPOSTA (scaricate o citate, non incollate)."""
    for f in s["fonti_da_consultare"]:
        if keep_na and f["status"] == "NON_APPLICABILE":
            continue
        f.update(status="PROPOSTA", examined=False, testo_incollato=False, source_ref=None, data_fonte=None,
                 riferimento_fonte=None, note="scaricato dal portale dall'utente e non incollato")
    return s


def fact_declared(value):
    return {"value": value, "status": "DICHIARATO", "note": NOTE, "examined": False, "source_ref": None,
            "data_fonte": None, "fonti": []}


def missing():
    return {"value": None, "status": "MANCANTE", "note": None, "examined": False, "source_ref": None,
            "data_fonte": None, "fonti": []}


def conflict(it, ref_a, date_a, said_a, ref_b, date_b, said_b, nulls=()):
    """Forma unica di una voce in CONFLITTO_FONTI."""
    it.update(status="CONFLITTO_FONTI", note="i due testi incollati riportano cose diverse", examined=True,
              source_ref=f"{ref_a}; {ref_b}", data_fonte=None, testo_letto=None,
              fonti=[{"source_ref": ref_a, "examined": True, "data_fonte": date_a, "riportato": said_a},
                     {"source_ref": ref_b, "examined": True, "data_fonte": date_b, "riportato": said_b}])
    for f in nulls:
        it[f] = None
    return it


class Base(unittest.TestCase):
    def errs(self, s):
        return vv.validate(s)

    def assertRejected(self, s, fragment):
        e = self.errs(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(self.errs(s), [])

    def assertFormulaRejected(self, s, path_setter, texts):
        for text in texts:
            t = copy.deepcopy(s); path_setter(t, text)
            self.assertRejected(t, "formula di conclusione")


def req(s, iid="r1"):
    return item(s, "requisiti", iid)


def prova(s, iid="p1"):
    return item(s, "prove", iid)


def slot(iid, rid):
    return {"id": iid, "requisito_id": rid, "descrizione": None, "testo_letto": None, "riferimento_fonte": None,
            "fonti_ids": [], "documenti_ids": [], "status": "PROPOSTA",
            "note": "casella proposta dalla skill: prova da fornire per il requisito", "examined": False,
            "source_ref": None, "data_fonte": None, "fonti": []}


class EligibilityChecker(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_requirements_only_read_in_call_texts(self):
        s = base(); declared(req(s), condizione_come_scritta=None); partial(s)
        self.assertRejected(s, "si legge solo in un testo incollato")
        s = base(); req(s).update(fonti_ids=[], documenti_ids=["d1"])
        self.assertRejected(s, "non in un documento dell'utente")
        s = base(); req(s)["condizione_come_scritta"] = None
        self.assertRejected(s, "condizione_come_scritta reale richiesta")
        s = base(); req(s)["condizione_come_scritta"] = "at least 3 legal entities"
        self.assertRejected(s, "non compaiono nel testo letto")

    def test_every_requirement_has_a_proof_row(self):
        s = base(); s["prove"] = [prova(s, "p2")]; partial(s)
        self.assertRejected(s, "almeno una riga in prove")
        s["prove"].append(slot("p3", "r1"))
        self.assertValid(s)
        t = copy.deepcopy(s); t["prove"].append(slot("p4", "r1"))
        self.assertRejected(t, "una sola casella PROPOSTA")
        t = copy.deepcopy(s); t["prove"].append(slot("p4", "r2"))
        self.assertRejected(t, "ha già una prova")
        t = copy.deepcopy(s); t["prove"][1]["descrizione"] = "visura"
        self.assertRejected(t, "PROPOSTA è una casella vuota")

    def test_declared_proof_stays_open(self):
        s = base(); declared(prova(s), note=NOTE + ": «abbiamo sede legale in Italia»",
                             descrizione="sede legale in Italia, come detta dall'utente")
        partial(s, "prova dichiarata e non letta")
        s["questions"] = [{"id": "q1", "text": "Può incollare la visura con la sede legale?", "resolves": "p1"}]
        self.assertValid(s)
        s["outcome"], s["outcome_reason"] = "COMPLETO", None
        self.assertRejected(s, "COMPLETO")

    def test_read_proof_needs_user_document(self):
        s = base(); prova(s).update(documenti_ids=[], fonti_ids=["f3"])
        self.assertRejected(s, "documento fornito dall'utente")

    def test_not_applicable_requirement_has_no_proof(self):
        s = base(); req(s, "r2").update(status="NON_APPLICABILE", condizione_come_scritta=None,
                                       note="l'utente dichiara nel messaggio: «la dichiarazione la presenta solo il coordinatore e noi non lo siamo»")
        self.assertRejected(s, "nessuna prova collegata")
        s["prove"] = [prova(s)]
        self.assertValid(s)

    def test_no_eligibility_conclusion_or_threshold(self):
        def set_descr(t, text): prova(t)["descrizione"] = text
        self.assertFormulaRejected(base(), set_descr, (
            "requisito soddisfatto", "siete ammissibili", "potete partecipare come coordinatore", "SODDISFATTO",
            "COERENTE_PRELIMINARE", "avete diritto al contributo", "l'organizzazione è finanziabile"))
        s = base(); req(s)["descrizione"] = "servono almeno tre partner"
        self.assertRejected(s, "soglia di partecipazione")
        s = base(); s["fonti_da_consultare"][0]["descrizione"] = "pagina del topic: requisito standard"
        self.assertRejected(s, "soglia di partecipazione")
        for key in ("esito_preliminare", "compatibilita", "rimediabilita", "finanziabilita"):
            s = base(); req(s)[key] = "x"
            self.assertRejected(s, "campo di conclusione")
        s = base(); req(s)["descrizione"] = "accesso condizionato alla registrazione, come scritto"
        self.assertValid(s)

    def test_conflict_single_form(self):
        s = base()
        conflict(req(s), "allegati generali del 2026-09-15, sezione B", "2026-09-15", "Member State or Associated Country",
                 "rettifica del 2026-12-10, paragrafo 2", "2026-12-10", "Member State only",
                 nulls=("condizione_come_scritta",))
        f4 = s["fonti_da_consultare"][3]
        f4.update(status="VERIFICATO", testo_incollato=True, examined=True, data_fonte="2026-12-10",
                  source_ref="rettifica della call incollata dall'utente, del 2026-12-10", riferimento_fonte="paragrafo 2",
                  note="testo incollato dall'utente ed esaminato")
        partial(s, "requisito in conflitto fra allegati e rettifica")
        s["questions"] = [{"id": "q1", "text": "Quale testo fa fede per lo stabilimento dei partecipanti?", "resolves": "r1"}]
        self.assertRejected(s, "elencano entrambi i testi")  # seconda prova cieca UE, Tema 10
        req(s)["fonti_ids"] = sorted(set(req(s)["fonti_ids"]) | {"f4"})
        self.assertValid(s)

    def test_missing_opportunity_blocks(self):
        s = unpasted(base(), keep_na=False); s["requisiti"] = []; s["prove"] = []; s["documenti"] = []
        s["opportunita"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "opportunità non indicata"
        s["questions"] = [{"id": "q1", "text": "Quale call o topic deve riguardare la scheda?", "resolves": "opportunita"}]
        self.assertValid(s)

    def test_read_text_needs_requirement(self):
        s = base(); s["requisiti"] = []; s["prove"] = []; partial(s)
        self.assertRejected(s, "almeno un requisito letto")


if __name__ == "__main__":
    unittest.main()
