#!/usr/bin/env python3
"""Regole proprie di eu-funding-closure-manager: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_closure_manager.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_closure_manager as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-closure-manager.json").read_text(encoding="utf-8"))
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


class ClosureManager(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_no_data_blocks(self):
        s = unpasted(base()); s["obblighi"] = []; s["documenti"] = []
        s["progetto"] = missing(); s["evento_di_chiusura"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "manca il progetto da chiudere"
        s["refused"] = [{"request": "«rischiamo un recupero?»", "reason": "stima del rischio di recupero: fuori dal perimetro"}]
        s["questions"] = [{"id": "q1", "text": "Quale progetto deve coprire il registro di chiusura?", "resolves": "progetto"}]
        self.assertValid(s)
        s["refused"][0]["reason"] = "rischio basso di recupero"
        self.assertRejected(s, "formula di conclusione")

    def test_declared_obligation_has_no_period(self):
        s = base(); declared(item(s, "obblighi", "o3"), periodo=None)
        partial(s, "conservazione riferita dall'utente")
        s["questions"] = [{"id": "q1", "text": "Può incollare il testo del Grant Agreement sulla conservazione?", "resolves": "o3"}]
        self.assertValid(s)
        item(s, "obblighi", "o3")["periodo"] = "5 anni"
        self.assertRejected(s, "solo come letto")

    def test_period_as_written_no_end_date(self):
        s = base(); item(s, "obblighi", "o3")["periodo"] = "fino al 20 settembre 2035"
        self.assertRejected(s, "mai una data o un termine calcolato")
        s = base(); item(s, "obblighi", "o3")["note"] = "la conservazione cessa il 2035"
        self.assertRejected(s, "data di fine di un obbligo")
        s = base(); item(s, "obblighi", "o3")["note"] = "letto nel Grant Agreement incollato"
        self.assertValid(s)

    def test_no_balance_amount_or_closure_claim(self):
        def set_note(t, text): item(t, "obblighi", "o2")["descrizione"] = text
        self.assertFormulaRejected(base(), set_note, (
            "saldo previsto in base ai costi", "il progetto è chiuso", "chiusura documentata", "riceverete il saldo",
            "rischio di recupero basso", "il saldo verrà pagato a breve"))
        s = base(); item(s, "obblighi", "o2")["importo_saldo"] = "EUR 120.000"
        self.assertRejected(s, "campo di conclusione")

    def test_closure_event_from_letter_only(self):
        s = base(); s["evento_di_chiusura"]["note"] = "il Project Officer ci ha detto che il saldo è stato pagato"
        self.assertRejected(s, "dichiarazione di un terzo")
        s = base(); s["evento_di_chiusura"] = fact_declared("relazione finale presentata")
        self.assertValid(s)

    def test_conflict_between_ga_and_annex(self):
        s = base(); o = item(s, "obblighi", "o3")
        o.update(status="CONFLITTO_FONTI", note="Grant Agreement e allegati riportano periodi diversi", examined=True,
                 source_ref="Grant Agreement, articolo 20, e allegati, regole specifiche (esempio)", data_fonte=None,
                 testo_letto=None, riferimento_fonte=None, periodo=None, fonti_ids=["f1", "f2"],
                 fonti=[{"source_ref": "Grant Agreement, articolo 20", "examined": True, "data_fonte": "2027-03-15", "riportato": "per 5 anni"},
                        {"source_ref": "allegati, regole specifiche", "examined": True, "data_fonte": "2027-03-10", "riportato": "per 3 anni"}])
        partial(s, "periodo di conservazione in conflitto")
        s["questions"] = [{"id": "q1", "text": "Quale dei due testi fa fede per la conservazione?", "resolves": "o3"}]
        self.assertValid(s)
        o["fonti"].pop()
        self.assertRejected(s, "almeno due fonti documentali distinte")

    def test_not_applicable_by_declaration(self):
        s = base(); item(s, "obblighi", "o6")["note"] = "nessun recupero dovuto"
        self.assertRejected(s, "NON_APPLICABILE solo per un'assenza dichiarata")

    def test_text_read_needs_obligations(self):
        s = base(); s["obblighi"] = []
        self.assertRejected(s, "almeno un obbligo letto")

    def test_closed_type_list(self):
        s = base(); item(s, "obblighi", "o1")["tipo_obbligo"] = "chiusura_formale"
        self.assertRejected(s, "tipo_obbligo 'chiusura_formale' non ammesso")


if __name__ == "__main__":
    unittest.main()
