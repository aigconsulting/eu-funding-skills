import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_partnership_designer as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-partnership-designer.json").read_text(encoding="utf-8"))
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
    return item(s, "requisiti_consorzio", iid)


def partner(s, iid="p2"):
    return item(s, "partner", iid)


def slot(iid, ruolo="coordinatore"):
    return {"id": iid, "denominazione": None, "ruolo": ruolo, "paese": None, "tipo_ente": None, "apporto": None,
            "testo_letto": None, "riferimento_fonte": None, "fonti_ids": [], "documenti_ids": [], "status": "PROPOSTA",
            "note": "casella proposta dalla skill: coordinatore da indicare", "examined": False, "source_ref": None,
            "data_fonte": None, "fonti": []}


def public_record(s):
    s["documenti"].append({"id": "d9", "categoria": "record_pubblico", "descrizione": "scheda di un progetto passato",
                           "fornito": True, "status": "VERIFICATO", "note": "documento incollato dall'utente ed esaminato",
                           "examined": True, "source_ref": "scheda di progetto incollata, del 2025-03-01, sezione Participants",
                           "data_fonte": "2025-03-01", "fonti": []})
    return s


class PartnershipDesigner(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_consortium_requirements_only_read(self):
        s = base(); declared(req(s), condizione_come_scritta=None); partial(s)
        self.assertRejected(s, "si legge solo in un testo incollato")
        s = base(); req(s)["condizione_come_scritta"] = "at least 4 independent legal entities"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); req(s).update(fonti_ids=[], documenti_ids=["d1"])
        self.assertRejected(s, "non in un documento dell'utente")

    def test_declared_partner_stays_open(self):
        s = base(); declared(partner(s), note=NOTE + ": «Esempio Materiali GmbH, impresa tedesca, sarà beneficiario»")
        partial(s, "partner dichiarato e non letto")
        s["questions"] = [{"id": "q1", "text": "Può incollare la lettera di impegno di Esempio Materiali GmbH?", "resolves": "p2"}]
        self.assertValid(s)
        s["outcome"], s["outcome_reason"] = "COMPLETO", None
        self.assertRejected(s, "COMPLETO")

    def test_public_record_never_confirms_adhesion(self):
        s = public_record(base()); partner(s).update(documenti_ids=["d9"])
        self.assertRejected(s, "non conferma un'adesione")
        partner(s).update(status="DA_CONFERMARE", note="letto solo in un record pubblico di progetti passati")
        partial(s, "partner da confermare")
        self.assertValid(s)

    def test_coordinator_slot(self):
        s = base(); s["partner"] = [partner(s, "p2"), partner(s, "p3")]; partial(s, "coordinatore da indicare")
        s["partner"].append(slot("p9"))
        self.assertValid(s)
        t = copy.deepcopy(s); t["partner"].append(slot("p8", "beneficiario"))
        self.assertRejected(t, "casella PROPOSTA solo per un tipo obbligatorio")
        t = copy.deepcopy(base()); t["partner"].append(slot("p9")); partial(t)
        self.assertRejected(t, "ha già una voce")
        t = copy.deepcopy(s); t["partner"][-1]["denominazione"] = "Ente Esempio"
        self.assertRejected(t, "PROPOSTA è una casella vuota")

    def test_no_consortium_conclusion_quality_or_threshold(self):
        def set_descr(t, text): req(t)["descrizione"] = text
        self.assertFormulaRejected(base(), set_descr, (
            "il consorzio è ammissibile", "il partenariato risulta completo", "i partner coprono il requisito",
            "partner ideale per il progetto", "manca un partner", "partner coerente con il vostro progetto",
            "è un partner eccellente"))
        s = base(); req(s)["descrizione"] = "servono almeno tre paesi"
        self.assertRejected(s, "soglia di consorzio")
        s = base(); s["fonti_da_consultare"][0]["descrizione"] = "pagina del topic: requisito standard"
        self.assertRejected(s, "soglia di consorzio")

    def test_no_personal_data(self):
        s = base(); partner(s)["apporto"] = "prove di laboratorio con il prof. Rossi"
        self.assertRejected(s, "dato personale")
        for key in ("referente", "email", "telefono", "contatto"):
            s = base(); partner(s)[key] = "x"
            self.assertRejected(s, "campo")

    def test_values_and_duplicates(self):
        s = base(); partner(s)["ruolo"] = "partner"
        self.assertRejected(s, "non ammesso")
        s = base(); partner(s)["tipo_ente"] = "pmi"
        self.assertRejected(s, "non ammesso")
        s = base(); s["partner"].append(dict(copy.deepcopy(partner(s)), id="p4"))
        self.assertRejected(s, "un ente, una voce")

    def test_project_title_from_front_page(self):
        # Seconda prova cieca UE, Tema 9: il titolo nel frontespizio della bozza datata identifica il progetto.
        s = base()
        s["progetto"] = {"value": "CIRCULAR-BUILD: materiali circolari per l'edilizia (esempio inventato)",
                         "status": "VERIFICATO", "note": "titolo letto nel frontespizio della bozza incollata",
                         "examined": True, "data_fonte": "2027-06-05", "fonti": [],
                         "source_ref": "bozza della parte A incollata dall'utente, versione del 2027-06-05, frontespizio"}
        self.assertValid(s)
        s["progetto"].update(value=None, status="DA_CONFERMARE", data_fonte=None,
                             note="titolo letto solo nel frontespizio della bozza incollata: da confermare")
        self.assertRejected(partial(s), "identifica il progetto")

    def test_conflict_single_form(self):
        s = base()
        conflict(partner(s), "bozza del 2027-06-05, tabella Participants", "2027-06-05", "DE — beneficiary",
                 "lettera del 2027-05-28, paragrafo 1", "2027-05-28", "partner associato",
                 nulls=("ruolo",))
        partial(s, "ruolo in conflitto fra bozza e lettera")
        s["questions"] = [{"id": "q1", "text": "Quale testo fa fede per il ruolo di Esempio Materiali GmbH?", "resolves": "p2"}]
        self.assertValid(s)

    def test_missing_opportunity_blocks(self):
        s = unpasted(base(), keep_na=False); s["requisiti_consorzio"] = []; s["partner"] = []; s["documenti"] = []
        s["opportunita"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "opportunità non indicata"
        s["questions"] = [{"id": "q1", "text": "Quale call o topic deve riguardare la scheda?", "resolves": "opportunita"}]
        self.assertValid(s)
        s["partner"] = [slot("p9")]
        self.assertRejected(s, "scheda bloccata")

    def test_read_call_needs_requirement(self):
        s = base(); s["requisiti_consorzio"] = []; partial(s)
        self.assertRejected(s, "almeno un requisito di consorzio")


if __name__ == "__main__":
    unittest.main()
