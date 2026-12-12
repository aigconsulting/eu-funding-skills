#!/usr/bin/env python3
"""Regole proprie di eu-funding-procurement-checker: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_procurement_checker.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_procurement_checker as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-procurement-checker.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2027-04-02"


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


class ProcurementChecker(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_rules_only_read(self):
        s = base(); declared(item(s, "regole", "r1"))
        self.assertRejected(s, "stato DICHIARATO non ammesso")

    def test_declared_purchase_open_and_document_request(self):
        s = base(); a = declared(item(s, "acquisti", "a1"), procedura="«tre preventivi»".strip("«»"))
        s["aritmetica"] = []
        partial(s, "acquisto riferito dall'utente")
        s["documenti"] = [d for d in s["documenti"] if d["id"] != "d1"]
        s["questions"] = [{"id": "q1", "text": "Può fornire il contratto di fornitura del banco di prova?", "resolves": "a1"}]
        self.assertValid(s)
        s["outcome"], s["outcome_reason"] = "COMPLETO", None; s["questions"] = []
        self.assertRejected(s, "COMPLETO incompatibile")

    def test_amount_as_written(self):
        s = base(); item(s, "acquisti", "a1")["importo"] = "EUR 66.000"
        self.assertRejected(s, "non compare nel valore scritto")
        s = base(); item(s, "acquisti", "a1").update(importo="EUR 66.000", numero=66000)
        s["aritmetica"] = []
        self.assertRejected(s, "mai una data o un termine calcolato")

    def test_no_threshold_or_conformity_conclusion(self):
        def set_note(t, text): item(t, "acquisti", "a3")["note"] = text
        self.assertFormulaRejected(base(), set_note, (
            "importo sotto la soglia europea", "la procedura è corretta", "l'affidamento è legittimo",
            "non c'è conflitto di interessi", "frazionamento evidente", "il beneficiario rispetta le regole",
            "acquisto conforme", "il costo è ammissibile"))
        s = base(); item(s, "acquisti", "a3")["soglia_applicabile"] = "x"
        self.assertRejected(s, "campo di conclusione")
        s = base(); item(s, "regole", "r1")["descrizione"] = "regola sul miglior rapporto qualità-prezzo e sulla prevenzione dei conflitti di interessi"
        self.assertValid(s)

    def test_rule_links(self):
        s = base(); item(s, "acquisti", "a1")["regole_ids"] = ["r9"]
        self.assertRejected(s, "regole_ids 'r9'")

    def test_arithmetic_same_type_only(self):
        s = base(); s["aritmetica"][0]["operandi"] = ["a1", "a2"]; s["aritmetica"][0]["risultato"] = 144000
        self.assertRejected(s, "stesso tipo")

    def test_cited_document_not_provided(self):
        s = base(); d = item(s, "documenti", "d2")
        d.update(fornito=False, status="DICHIARATO", note="dichiarato nel messaggio dell'utente del 2028-05-20",
                 examined=False, source_ref=None, data_fonte=None)
        self.assertRejected(s, "fonti_ids o documenti_ids indicano almeno un testo incollato")

    def test_no_text_asks_for_it(self):
        s = unpasted(base()); s["regole"] = []; s["documenti"] = []; s["aritmetica"] = []
        s["acquisti"] = [declared(item(base(), "acquisti", "a3"), regole_ids=[])]
        partial(s, "Grant Agreement non incollato")
        s["questions"] = [{"id": "q1", "text": "Può incollare il testo del Grant Agreement sugli acquisti?", "resolves": "f1"}]
        self.assertValid(s)
        s["questions"] = []
        self.assertRejected(s, "una domanda che ne chieda il testo")

    def test_not_applicable_source_needs_user_declaration(self):
        s = base(); item(s, "fonti_da_consultare", "f3")["note"] = "beneficiario privato"
        self.assertRejected(s, "NON_APPLICABILE solo per un'assenza dichiarata")


if __name__ == "__main__":
    unittest.main()
