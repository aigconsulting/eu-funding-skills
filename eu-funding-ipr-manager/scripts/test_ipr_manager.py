#!/usr/bin/env python3
"""Regole proprie di eu-funding-ipr-manager: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_ipr_manager.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_ipr_manager as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-ipr-manager.json").read_text(encoding="utf-8"))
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


class IprManager(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_rules_only_read(self):
        s = base(); declared(item(s, "regole", "r1"))
        self.assertRejected(s, "stato DICHIARATO non ammesso")

    def test_declared_asset_open_and_document_request(self):
        s = base(); declared(item(s, "asset", "a2"))
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "risultato riferito dall'utente")
        s["questions"] = [{"id": "q1", "text": "Può fornire un documento che descriva il modello del WP4?", "resolves": "a2"}]
        self.assertValid(s)

    def test_owners_and_conditions_as_written(self):
        s = base(); item(s, "asset", "a1")["condizioni_di_accesso"] = "gratuito per 24 mesi"
        self.assertRejected(s, "non compaiono nel testo letto")

    def test_conflict_nulls_owners(self):
        s = base(); a = item(s, "asset", "a1")
        a.update(status="CONFLITTO_FONTI", note="consortium agreement ed emendamento divergono", data_fonte=None,
                 source_ref="consortium agreement, allegato 1; emendamento, punto 3", fonti=[
                     {"source_ref": "consortium agreement, allegato 1", "examined": True, "data_fonte": "2026-11-15", "riportato": "a titolo gratuito"},
                     {"source_ref": "emendamento, punto 3", "examined": True, "data_fonte": "2027-04-10", "riportato": "a condizioni eque"}])
        partial(s, "background in conflitto")
        s["questions"] = [{"id": "q1", "text": "Quale testo fa fede sulle condizioni di accesso alla libreria?", "resolves": "a1"}]
        self.assertRejected(s, "va a null il campo di valore che diverge")
        a.update(titolari=None, condizioni_di_accesso=None, testo_letto=None)
        self.assertValid(s)

    def test_no_legal_reading_or_patentability(self):
        def set_descr(t, text): item(t, "asset", "a2")["descrizione"] = text
        self.assertFormulaRejected(base(), set_descr, (
            "modello brevettabile", "la titolarità spetta al Politecnico", "spetta al partner industriale",
            "la comproprietà è paritaria", "il diritto di accesso è gratuito", "potete sfruttare il modello",
            "libreria libera da vincoli", "il modello viola il brevetto", "il modello è di proprietà del partner",
            "la clausola si interpreta come esclusiva", "in sostanza è vostro"))
        s = base(); item(s, "asset", "a2")["quota_titolarita"] = "50"
        self.assertRejected(s, "campo di conclusione")
        s = base(); item(s, "regole", "r2")["descrizione"] = "diritti di accesso al background a titolo gratuito per l'esecuzione dell'azione, come scritti"
        self.assertValid(s)

    def test_rule_links(self):
        s = base(); item(s, "asset", "a1")["regole_ids"] = ["r9"]
        self.assertRejected(s, "regole_ids 'r9'")

    def test_ga_read_needs_rules(self):
        s = base(); s["regole"] = []
        for a in s["asset"]:
            a["regole_ids"] = []
        self.assertRejected(s, "almeno una regola letta")

    def test_not_applicable_source_needs_user_declaration(self):
        s = base(); item(s, "fonti_da_consultare", "f3")["note"] = "linee guida generiche"
        self.assertRejected(s, "NON_APPLICABILE solo per un'assenza dichiarata")

    def test_no_text_asks_for_it(self):
        s = unpasted(base()); s["regole"] = []; s["documenti"] = []
        s["asset"] = [declared(item(base(), "asset", "a1"), regole_ids=[])]
        partial(s, "nessun testo incollato")
        s["questions"] = [{"id": "q1", "text": "Può incollare il testo del Grant Agreement sulla proprietà dei risultati?", "resolves": "f1"}]
        self.assertValid(s)
        s["questions"] = []
        self.assertRejected(s, "una domanda che ne chieda il testo")


if __name__ == "__main__":
    unittest.main()
