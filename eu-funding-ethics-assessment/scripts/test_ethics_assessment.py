#!/usr/bin/env python3
"""Regole proprie di eu-funding-ethics-assessment: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_ethics_assessment.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_ethics_assessment as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-ethics-assessment.json").read_text(encoding="utf-8"))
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


class EthicsAssessment(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_questions_only_read(self):
        s = base(); declared(item(s, "domande_modulo", "m3"), evidenze_richieste=None)
        self.assertRejected(s, "stato DICHIARATO non ammesso")

    def test_answer_refers_to_read_question(self):
        s = base(); item(s, "risposte", "a3")["domanda_id"] = "m9"
        self.assertRejected(s, "domanda_id 'm9'")
        s = base(); item(s, "risposte", "a3")["domanda_id"] = "m1"
        self.assertRejected(s, "ha già una risposta")

    def test_declared_answer_closes_question(self):
        s = base(); declared(item(s, "risposte", "a1"), risposta="Sì")
        item(s, "risposte", "a1")["note"] = "dichiarato nel messaggio dell'utente del 2027-06-10: «sì, coinvolgiamo anziani»"
        self.assertValid(s)
        item(s, "risposte", "a1")["risposta"] = None
        self.assertRejected(s, "richiede la risposta")

    def test_unanswered_question_open_and_askable(self):
        s = base(); s["risposte"] = [a for a in s["risposte"] if a["id"] != "a3"]
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "domanda sugli animali senza risposta")
        s["questions"] = [{"id": "q1", "text": "Che cosa risponde alla domanda del modulo sull'uso di animali?", "resolves": "m3"}]
        self.assertValid(s)

    def test_not_applicable_question_needs_no_answer(self):
        s = base(); s["risposte"] = [a for a in s["risposte"] if a["id"] != "a3"]
        m = item(s, "domande_modulo", "m3")
        m.update(status="NON_APPLICABILE", data_fonte=None,
                 note="l'utente dichiara nel messaggio del 2027-06-10 che la domanda non lo riguarda: «non usiamo animali»")
        self.assertValid(s)
        m["note"] = "domanda senza effetti per questo progetto"
        self.assertRejected(s, "NON_APPLICABILE solo per un'assenza dichiarata")

    def test_cited_opinion_never_verified(self):
        s = base(); d = item(s, "documenti", "d2")
        d.update(fornito=False, status="VERIFICATO", examined=False, source_ref=None, data_fonte=None)
        self.assertRejected(s, "documento citato e non fornito")
        d.update(status="DICHIARATO", note="riferito dall'utente nel messaggio del 2027-06-10: il comitato ci ha detto «approvato»")
        partial(s, "parere del comitato non fornito")
        s["questions"] = [{"id": "q1", "text": "Può fornire il parere del comitato etico?", "resolves": "d2"}]
        self.assertValid(s)

    def test_no_ethics_judgement(self):
        def set_descr(t, text): item(t, "domande_modulo", "m1")["descrizione"] = text
        self.assertFormulaRejected(base(), set_descr, (
            "nessuna questione etica", "il progetto non presenta problemi etici", "questioni etiche risolte",
            "attività eticamente accettabile", "parere del comitato ottenuto", "autorizzazione già rilasciata",
            "il comitato etico ha approvato", "consenso valido", "non serve il parere", "esente dal parere",
            "significa che basta il consenso"))
        s = base(); item(s, "risposte", "a1")["esito_etico"] = "x"
        self.assertRejected(s, "campo di conclusione")
        s = base(); item(s, "documenti", "d2")["descrizione"] = "parere del comitato etico territoriale sullo studio pilota"
        self.assertValid(s)

    def test_evidence_as_written(self):
        s = base(); item(s, "domande_modulo", "m1")["evidenze_richieste"] = "moduli di consenso per 30 partecipanti"
        self.assertRejected(s, "non compaiono nel testo letto")

    def test_read_module_needs_questions(self):
        s = base(); s["domande_modulo"] = []; s["risposte"] = []
        partial(s, "nessuna domanda letta")
        self.assertRejected(s, "almeno una domanda letta")

    def test_no_text_asks_for_it(self):
        s = unpasted(base()); s["domande_modulo"] = []; s["risposte"] = []; s["documenti"] = []
        partial(s, "modulo non incollato")
        s["questions"] = [{"id": "q1", "text": "Può incollare il modulo di autovalutazione etica della call?", "resolves": "f1"}]
        self.assertValid(s)
        s["questions"] = []
        self.assertRejected(s, "una domanda che ne chieda il testo")

    def test_blocked_sheet(self):
        s = unpasted(base(), keep_na=False); s["domande_modulo"] = []; s["documenti"] = []
        s["risposte"] = []; s["progetto"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "progetto non indicato"
        s["refused"] = [{"request": "ci sono problemi etici?", "reason": "giudizio etico sul progetto: fuori dal perimetro"}]
        s["questions"] = [{"id": "q1", "text": "Quale progetto deve coprire la self-assessment?", "resolves": "progetto"}]
        self.assertValid(s)
        s["questions"] = []
        self.assertRejected(s, "richiede almeno una domanda")


if __name__ == "__main__":
    unittest.main()
