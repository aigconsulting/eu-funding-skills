#!/usr/bin/env python3
"""Regole proprie di eu-funding-dnsh-checker: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_dnsh_checker.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_dnsh_checker as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-dnsh-checker.json").read_text(encoding="utf-8"))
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


def blank_obj(o):
    o.update(status="MANCANTE", note=None, examined=False, source_ref=None, data_fonte=None, testo_letto=None,
             riferimento_fonte=None, fonti_ids=[], documenti_ids=[], regole_ids=[], evidenze_indicate=None,
             descrizione="nessuna dichiarazione né testo letto su questo obiettivo")
    return o


class DnshChecker(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_rules_only_read(self):
        s = base(); declared(item(s, "regole", "r1"))
        self.assertRejected(s, "stato DICHIARATO non ammesso")

    def test_six_objectives_in_operational_sheet(self):
        s = base(); s["obiettivi"] = [o for o in s["obiettivi"] if o["id"] != "o6"]
        self.assertRejected(s, "tutti e sei gli obiettivi")
        s = base(); blank_obj(item(s, "obiettivi", "o6")); partial(s, "obiettivo biodiversità senza dichiarazione")
        s["questions"] = [{"id": "q1", "text": "Che cosa riporta l'autovalutazione sulla biodiversità?", "resolves": "o6"}]
        self.assertValid(s)

    def test_one_entry_per_objective(self):
        s = base(); item(s, "obiettivi", "o6")["obiettivo"] = "economia_circolare"
        self.assertRejected(s, "già registrato")

    def test_missing_objective_has_empty_fields(self):
        s = base(); o = blank_obj(item(s, "obiettivi", "o6")); o["evidenze_indicate"] = "planimetria"
        partial(s, "obiettivo biodiversità senza dichiarazione")
        self.assertRejected(s, "MANCANTE: nessuna dichiarazione")

    def test_blocked_sheet_only_declared_objectives(self):
        s = base(); s["call_o_misura"] = missing(); s["regole"] = []; s["documenti"] = []
        unpasted(s, keep_na=False)
        s["obiettivi"] = [declared(item(base(), "obiettivi", "o4"), regole_ids=[], evidenze_indicate=None)]
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "call o misura non indicata"
        s["questions"] = [{"id": "q1", "text": "Quale call o misura deve coprire il registro DNSH?", "resolves": "call_o_misura"}]
        self.assertValid(s)
        s["obiettivi"].append(blank_obj(item(base(), "obiettivi", "o6")))
        self.assertRejected(s, "voce MANCANTE in una scheda bloccata")

    def test_declared_objective_stays_open(self):
        s = base(); declared(item(s, "obiettivi", "o6"), evidenze_indicate=None)
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "obiettivo dichiarato in chat")
        s["questions"] = [{"id": "q1", "text": "Può fornire la planimetria del sito indicata per la biodiversità?", "resolves": "o6"}]
        self.assertValid(s)

    def test_no_dnsh_conclusion(self):
        def set_descr(t, text): item(t, "obiettivi", "o5")["descrizione"] = text
        self.assertFormulaRejected(base(), set_descr, (
            "il progetto rispetta il DNSH", "DNSH rispettato", "l'attività non arreca danno significativo",
            "nessun danno significativo", "danno significativo escluso", "attività allineata alla tassonomia",
            "contributo sostanziale dimostrato", "le evidenze sono sufficienti", "misure efficaci",
            "l'obiettivo acque è non pertinente", "in sostanza va bene"))
        s = base(); item(s, "obiettivi", "o5")["valutazione_danno"] = "x"
        self.assertRejected(s, "campo di conclusione")
        s = base(); item(s, "regole", "r1")["descrizione"] = "richiesta di rispettare il principio DNSH nei progetti finanziati"
        self.assertValid(s)

    def test_read_words_as_written(self):
        s = base(); item(s, "obiettivi", "o1")["testo_letto"] = "Mitigazione: la linea non arreca danno significativo; evidenza: contratto di fornitura."
        self.assertValid(s)
        s = base(); item(s, "obiettivi", "o1")["evidenze_indicate"] = "contratto di fornitura per 3 anni"
        self.assertRejected(s, "non compaiono nel testo letto")

    def test_rule_links(self):
        s = base(); item(s, "obiettivi", "o1")["regole_ids"] = ["r9"]
        self.assertRejected(s, "regole_ids 'r9'")

    def test_not_applicable_objective_needs_user_declaration(self):
        s = base(); item(s, "obiettivi", "o3")["note"] = "obiettivo senza effetti per questa attività"
        self.assertRejected(s, "NON_APPLICABILE solo per un'assenza dichiarata")

    def test_no_text_asks_for_it(self):
        s = unpasted(base()); s["regole"] = []; s["documenti"] = []
        s["obiettivi"] = [blank_obj(o) for o in s["obiettivi"]]
        partial(s, "avviso non incollato")
        s["questions"] = [{"id": "q1", "text": "Può incollare il testo dell'avviso sul DNSH?", "resolves": "f1"}]
        self.assertValid(s)
        s["questions"] = []
        self.assertRejected(s, "una domanda che ne chieda il testo")

    def test_conflict_single_form(self):
        s = base(); r = item(s, "regole", "r3")
        r.update(status="CONFLITTO_FONTI", note="guida e rettifica divergono sulle evidenze", data_fonte=None, testo_letto=None,
                 source_ref="guida DNSH, sezione 4.4; rettifica della guida, punto 2", fonti=[
                     {"source_ref": "guida DNSH, sezione 4.4", "examined": True, "data_fonte": "2027-01-15", "riportato": "relazione tecnica sui rifiuti"},
                     {"source_ref": "rettifica della guida, punto 2", "examined": True, "data_fonte": "2027-03-20", "riportato": "piano di gestione dei rifiuti"}])
        partial(s, "regola in conflitto fra guida e rettifica")
        s["questions"] = [{"id": "q1", "text": "Quale testo fa fede sulle evidenze per l'economia circolare?", "resolves": "r3"}]
        self.assertValid(s)
        r["data_fonte"] = "2027-03-20"
        self.assertRejected(s, "CONFLITTO_FONTI ha data_fonte null")


if __name__ == "__main__":
    unittest.main()
