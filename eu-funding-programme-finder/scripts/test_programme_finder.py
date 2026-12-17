import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_programme_finder as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-programme-finder.json").read_text(encoding="utf-8"))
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


def prog(s):
    return item(s, "programmi", "p1")


class ProgrammeFinder(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_named_programme_stays_open_until_read(self):
        s = unpasted(base()); declared(prog(s), forma_sostegno=None, modalita_gestione=None, periodo=None, budget=None,
                                       descrizione=None, note=NOTE + ": «il Programma Esempio Ricerca»")
        partial(s, "programma nominato e non letto")
        s["questions"] = [{"id": "q1", "text": "Può incollare il regolamento del programma?", "resolves": "f1"}]
        self.assertValid(s)
        s["outcome"], s["outcome_reason"] = "COMPLETO", None
        self.assertRejected(s, "COMPLETO")

    def test_read_programme_needs_official_text_not_user_document(self):
        s = base()
        s["documenti"] = [{"id": "d1", "categoria": "documento_interno", "descrizione": "nota interna sul programma",
                           "fornito": True, "status": "VERIFICATO", "note": "documento incollato dall'utente ed esaminato",
                           "examined": True, "source_ref": "nota interna incollata, del 2026-10-01, punto 1",
                           "data_fonte": "2026-10-01", "fonti": []}]
        prog(s).update(fonti_ids=[], documenti_ids=["d1"])
        self.assertRejected(s, "non in un documento dell'utente")

    def test_value_fields_as_written(self):
        s = base(); prog(s)["periodo"] = "2021-2027"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); prog(s)["budget"] = "95 milioni di euro"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); prog(s)["forma_sostegno"] = "sovvenzione"
        self.assertRejected(s, "non ammesso")
        s = base(); prog(s)["modalita_gestione"] = "mista"
        self.assertRejected(s, "non ammesso")

    def test_no_budget_from_memory_outside_budget_field(self):
        s = base(); prog(s)["descrizione"] = "programma con dotazione di 95 milioni"
        self.assertRejected(s, "importo di bilancio")
        s = base(); s["fonti_da_consultare"][0]["descrizione"] = "regolamento del programma da 2 miliardi"
        self.assertRejected(s, "importo di bilancio")

    def test_no_choice_or_ranking(self):
        def set_descr(t, text): prog(t)["descrizione"] = text
        self.assertFormulaRejected(base(), set_descr, (
            "programma coerente con il vostro progetto", "shortlist dei programmi", "da approfondire per primo",
            "vi propongo il programma", "la call è ancora aperta", "finanziamento garantito"))
        s = base(); prog(s)["shortlist"] = 1
        self.assertRejected(s, "campo di conclusione")
        s = base(); prog(s)["coerenza"] = "alta"
        self.assertRejected(s, "campo di conclusione")

    def test_duplicate_programme(self):
        s = base(); p2 = dict(copy.deepcopy(prog(s)), id="p2"); s["programmi"].append(p2)
        self.assertRejected(s, "stesso nome")

    def test_concordant_sources_take_latest_date(self):
        # Seconda prova cieca UE, Tema 12: voce letta in due fonti concordi: data_fonte la più recente.
        s = base(); self.assertEqual(prog(s)["data_fonte"], "2026-12-01")
        prog(s)["data_fonte"] = "2026-02-20"
        self.assertRejected(s, "la più recente delle loro date")

    def test_conflict_single_form(self):
        s = base()
        conflict(prog(s), "regolamento del 2026-02-20, articolo 3", "2026-02-20",
                 "periodo 2028-2034; dotazione indicativa del programma: 120 milioni di euro",
                 "pagina ufficiale del 2026-12-01, sezione Periodo", "2026-12-01", "periodo 2028-2033",
                 nulls=("periodo",))
        partial(s, "periodo in conflitto fra due testi")
        s["questions"] = [{"id": "q1", "text": "Quale testo fa fede per il periodo del programma?", "resolves": "p1"}]
        self.assertValid(s)

    def test_missing_objective_blocks(self):
        s = unpasted(base(), keep_na=False); s["programmi"] = []; s["obiettivo"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "obiettivo da finanziare non indicato"
        s["questions"] = [{"id": "q1", "text": "Quale obiettivo deve riguardare la scheda?", "resolves": "obiettivo"}]
        self.assertValid(s)
        s["outcome"] = "PARZIALE"
        self.assertRejected(s, "BLOCCATO_DA_DATI")

    def test_empty_register_is_open(self):
        s = unpasted(base()); s["programmi"] = []; partial(s, "nessun programma nominato o letto")
        s["questions"] = [{"id": "q1", "text": "Quale programma deve riguardare la scheda?", "resolves": "programmi"},
                          {"id": "q2", "text": "Può incollare il regolamento del programma?", "resolves": "f1"}]
        self.assertValid(s)
        t = copy.deepcopy(s); t["outcome"], t["outcome_reason"] = "COMPLETO", None
        self.assertRejected(t, "COMPLETO")

    def test_read_text_needs_a_programme(self):
        s = base(); s["programmi"] = []; partial(s, "registro vuoto")
        self.assertRejected(s, "almeno il programma letto")


    def test_page_opened_with_reading_tool_counts_as_read(self):
        s = base()
        f = item(s, "fonti_da_consultare", "f3")
        f.update(source_ref="https://commission.europa.eu/funding-tenders/find-funding/eu-funding-programmes_en, " + f["source_ref"],
                 note="pagina aperta con lo strumento di lettura web; data di consultazione")
        self.assertValid(s)

if __name__ == "__main__":
    unittest.main()
