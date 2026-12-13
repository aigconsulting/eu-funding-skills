#!/usr/bin/env python3
"""Regole proprie di eu-funding-state-aid-checker: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_state_aid_checker.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_state_aid_checker as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-state-aid-checker.json").read_text(encoding="utf-8"))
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


class StateAidChecker(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_rules_only_read(self):
        s = base(); declared(item(s, "regole", "r2"))
        self.assertRejected(s, "stato DICHIARATO non ammesso")

    def test_declared_aid_open_and_document_request(self):
        s = base(); declared(item(s, "aiuti_ricevuti", "a2"))
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "aiuto riferito dall'utente")
        s["questions"] = [{"id": "q1", "text": "Può fornire il decreto di concessione del voucher export?", "resolves": "a2"}]
        self.assertValid(s)

    def test_amount_and_date_as_written(self):
        s = base(); item(s, "aiuti_ricevuti", "a1")["importo"] = "EUR 13.000"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); item(s, "aiuti_ricevuti", "a1")["data_concessione"] = "2025-04-15"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); item(s, "aiuti_ricevuti", "a1")["numero"] = 13000; s["aritmetica"][0]["risultato"] = 21500
        self.assertRejected(s, "non compare nel valore scritto")

    def test_other_screening_facts_keep_partial(self):
        s = base(); s["gruppo"] = missing()
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "gruppo di imprese non indicato")
        s["questions"] = [{"id": "q1", "text": "Quali imprese collegate o associate ha l'impresa?", "resolves": "gruppo"}]
        self.assertValid(s)

    def test_no_qualification_residual_or_comparison(self):
        def set_descr(t, text): item(t, "aiuti_ricevuti", "a2")["descrizione"] = text
        self.assertFormulaRejected(base(), set_descr, (
            "il contributo è un aiuto di Stato", "non è aiuto", "rientra nel de minimis", "aiuto compatibile",
            "de minimis ancora disponibile", "residuo da utilizzare", "importo sotto il massimale",
            "entro il plafond", "supera la soglia", "rispetto al massimale", "cumulo consentito",
            "potete cumulare il voucher", "costituite un'impresa unica", "aiuti negli ultimi tre esercizi",
            "ESL calcolato sul prestito", "intensità applicabile al progetto"))
        s = base(); item(s, "aiuti_ricevuti", "a2")["residuo_de_minimis"] = 1
        self.assertRejected(s, "campo di conclusione")
        s = base(); item(s, "regole", "r2")["descrizione"] = "importo complessivo degli aiuti de minimis per impresa unica, come scritto"
        self.assertValid(s)

    def test_arithmetic_on_declared_values_only(self):
        s = base(); s["aritmetica"][0]["descrizione"] = "somma degli importi"
        self.assertRejected(s, "aritmetica sui valori indicati")
        s = base(); s["aritmetica"][0]["operandi"] = ["a1", "r2"]
        self.assertRejected(s, "nessuna costante")
        s = base(); s["aritmetica"][0]["risultato"] = 20000
        self.assertRejected(s, "diverso dall'aritmetica")

    def test_no_arithmetic_in_blocked_sheet(self):
        s = unpasted(base(), keep_na=False); s["regole"] = []; s["misura"] = missing()
        for a in s["aiuti_ricevuti"]:
            declared(a)
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "misura non indicata"
        s["questions"] = [{"id": "q1", "text": "Quale misura deve coprire lo screening?", "resolves": "misura"}]
        self.assertRejected(s, "nessuna operazione in una scheda bloccata")
        s["aritmetica"] = []
        self.assertValid(s)

    def test_question_without_merit_period(self):
        s = base(); declared(item(s, "aiuti_ricevuti", "a2")); partial(s, "aiuto dichiarato")
        s["questions"] = [{"id": "q1", "text": "Può incollare gli aiuti ricevuti negli ultimi tre esercizi?", "resolves": "a2"}]
        self.assertRejected(s, "formula di conclusione")

    def test_not_applicable_source_needs_user_declaration(self):
        s = base(); item(s, "fonti_da_consultare", "f2")["note"] = "bando senza regime notificato"
        self.assertRejected(s, "NON_APPLICABILE solo per un'assenza dichiarata")

    def test_no_text_asks_for_it(self):
        s = unpasted(base()); s["regole"] = []; s["aritmetica"] = []
        s["aiuti_ricevuti"] = [declared(item(base(), "aiuti_ricevuti", "a1"))]
        partial(s, "bando non incollato")
        s["questions"] = [{"id": "q1", "text": "Può incollare il testo del bando sul regime di aiuto?", "resolves": "f1"}]
        self.assertValid(s)
        s["questions"] = []
        self.assertRejected(s, "una domanda che ne chieda il testo")


if __name__ == "__main__":
    unittest.main()
