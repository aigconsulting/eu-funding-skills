#!/usr/bin/env python3
"""Regole proprie di eu-funding-data-management: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_data_management.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_data_management as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-data-management.json").read_text(encoding="utf-8"))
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
              riferimento_fonte=None, fonti_ids=[], documenti_ids=[], **kw)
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


class DataManagement(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_rules_only_read(self):
        s = base(); declared(item(s, "regole", "r2"))
        self.assertRejected(s, "stato DICHIARATO non ammesso")

    def test_declared_dataset_closes_with_note(self):
        s = base(); declared(item(s, "dataset", "ds1"))
        item(s, "dataset", "ds1")["note"] = "dichiarato nel messaggio dell'utente del 2027-06-10: «circa 20 GB, aperti dopo un anno»"
        self.assertValid(s)
        item(s, "dataset", "ds1")["note"] = None
        self.assertRejected(s, "DICHIARATO richiede una nota")

    def test_fields_as_written(self):
        s = base(); item(s, "dataset", "ds1")["volume"] = "25 GB"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); item(s, "dataset", "ds1")["conservazione"] = "15 anni nel repository di ateneo"
        self.assertRejected(s, "non compaiono nel testo letto")

    def test_durations_only_in_value_fields(self):
        s = base(); item(s, "dataset", "ds1")["nome"] = "misure delle boe conservate per 10 anni"
        self.assertRejected(s, "termine in ore, giorni, mesi o anni")

    def test_no_fair_or_open_access_conclusion(self):
        def set_name(t, text): item(t, "dataset", "ds2")["nome"] = text
        self.assertFormulaRejected(base(), set_name, (
            "i dati sono FAIR", "dataset FAIR compliant", "il piano rispetta i principi FAIR",
            "il dataset va reso aperto", "il repository è affidabile", "licenza compatibile con il GA",
            "i dati sono anonimi", "dataset esente dall'obbligo di accesso aperto", "significa che basta l'embargo"))
        s = base(); item(s, "dataset", "ds2")["obbligo_open_access"] = True
        self.assertRejected(s, "campo di conclusione")
        s = base(); item(s, "regole", "r2")["descrizione"] = "accesso ai dati della ricerca secondo il principio «il più aperto possibile», come scritto"
        self.assertValid(s)

    def test_rule_links(self):
        s = base(); item(s, "dataset", "ds1")["regole_ids"] = ["r9"]
        self.assertRejected(s, "regole_ids 'r9'")

    def test_read_rules_text_needs_rules(self):
        s = base(); s["regole"] = []
        for d in s["dataset"]:
            d["regole_ids"] = []
        self.assertRejected(s, "almeno una regola letta")

    def test_empty_register_open(self):
        s = base(); s["dataset"] = []
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "nessun dataset registrato")
        s["questions"] = [{"id": "q1", "text": "Quali dataset produce o riutilizza il progetto?", "resolves": "dataset"}]
        self.assertValid(s)

    def test_not_applicable_source_needs_user_declaration(self):
        s = base(); item(s, "fonti_da_consultare", "f3")["note"] = "linee guida superate"
        self.assertRejected(s, "NON_APPLICABILE solo per un'assenza dichiarata")

    def test_no_text_asks_for_it(self):
        s = unpasted(base()); s["regole"] = []; s["documenti"] = []
        s["dataset"] = [item(base(), "dataset", "ds3")]
        partial(s, "nessun testo incollato")
        s["questions"] = [{"id": "q1", "text": "Può incollare il testo del Grant Agreement sulla gestione dei dati?", "resolves": "f1"}]
        self.assertValid(s)
        s["questions"] = []
        self.assertRejected(s, "una domanda che ne chieda il testo")


if __name__ == "__main__":
    unittest.main()
