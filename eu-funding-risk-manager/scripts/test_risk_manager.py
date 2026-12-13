#!/usr/bin/env python3
"""Regole proprie di eu-funding-risk-manager: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_risk_manager.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_risk_manager as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-risk-manager.json").read_text(encoding="utf-8"))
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


class RiskManager(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_user_register_without_texts_is_partial(self):
        s = unpasted(base(), keep_na=False); s["rischi"] = [item(base(), "rischi", "r3")]
        partial(s, "proposta non incollata: rischi solo dichiarati")
        self.assertValid(s)
        s["outcome"], s["outcome_reason"] = "COMPLETO", None
        self.assertRejected(s, "COMPLETO incompatibile")

    def test_only_opinion_request_blocks(self):
        s = unpasted(base(), keep_na=False); s["rischi"] = []
        s["progetto"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "manca il progetto: richiesta di soli pareri"
        s["refused"] = [{"request": "«quanto è rischioso il nostro progetto?»", "reason": "punteggio di rischio e livello di rischio attribuiti dalla skill: fuori dal perimetro"}]
        s["questions"] = [{"id": "q1", "text": "Quale progetto deve coprire il registro dei rischi?", "resolves": "progetto"}]
        self.assertValid(s)

    def test_scale_values_only_declared_or_read(self):
        s = base(); r = item(s, "rischi", "r3")
        r["note"] = "dichiarato nel messaggio dell'utente del 2026-12-01"
        self.assertRejected(s, "la skill non attribuisce valori di scala")
        s = base(); item(s, "rischi", "r1")["probabilita_dichiarata"] = "3"
        self.assertRejected(s, "mai una data o un termine calcolato")
        s = base(); item(s, "rischi", "r3").update(probabilita_dichiarata=None, impatto_dichiarato=None,
                                                  note="dichiarato nel messaggio dell'utente del 2026-12-01")
        self.assertValid(s)

    def test_no_score_level_or_residual_risk(self):
        def set_note(t, text): item(t, "rischi", "r1")["note"] = text
        self.assertFormulaRejected(base(), set_note, (
            "rischio residuo basso dopo la misura", "livello di rischio elevato", "probabilità alta",
            "prodotto di probabilità e impatto pari a 6", "misura efficace", "rischio mitigato", "rischio alto"))
        s = base(); item(s, "rischi", "r1")["rischio_residuo"] = "basso"
        self.assertRejected(s, "campo di conclusione")
        s = base(); item(s, "rischi", "r1")["livello"] = "alto"
        self.assertRejected(s, "campo di conclusione")
        s = base(); item(s, "rischi", "r3")["note"] = ("dichiarato nel messaggio dell'utente del 2026-12-01: «per noi è un rischio "
                                                      "alto, probabilità 2 su 5 e impatto 4 su 5»")
        self.assertValid(s)

    def test_cause_event_effect_and_required_event(self):
        s = base(); item(s, "rischi", "r1")["evento"] = None
        self.assertRejected(s, "evento reale richiesto")

    def test_read_risk_needs_text_and_point(self):
        s = base(); item(s, "rischi", "r1")["riferimento_fonte"] = None
        self.assertRejected(s, "VERIFICATO richiede riferimento_fonte")

    def test_conflict_between_proposal_and_annex(self):
        s = base(); r = item(s, "rischi", "r2")
        r.update(status="CONFLITTO_FONTI", note="proposta e descrizione dell'azione riportano misure diverse", examined=True,
                 source_ref="proposta, sezione 3.2, e allegati, descrizione dell'azione (esempio)", data_fonte=None,
                 testo_letto=None, riferimento_fonte=None, probabilita_dichiarata=None, impatto_dichiarato=None,
                 fonti=[{"source_ref": "proposta, sezione 3.2", "examined": True, "data_fonte": "2026-09-17", "riportato": "accordi con due consorzi"},
                        {"source_ref": "descrizione dell'azione, tabella dei rischi", "examined": True, "data_fonte": "2027-03-15", "riportato": "accordi con un consorzio"}])
        partial(s, "misura del rischio sul pilota in conflitto")
        s["questions"] = [{"id": "q1", "text": "Quale dei due testi fa fede per le misure sul pilota?", "resolves": "r2"}]
        self.assertValid(s)
        r["probabilita_dichiarata"] = "bassa"
        self.assertValid(s)  # Tema 3: un campo concorde resta compilato; va a null solo quello che diverge
        for k, v in list(r.items()):
            if v is None and k not in ("testo_letto", "riferimento_fonte", "data_fonte", "note", "source_ref"):
                r[k] = "come scritto nel testo"
        self.assertRejected(s, "va a null il campo di valore che diverge")

    def test_not_applicable_risk_keeps_description(self):
        s = base(); r = item(s, "rischi", "r1")
        r.update(status="NON_APPLICABILE", note="l'utente dichiara nel messaggio del 2026-12-12: «il rischio 1 non vale più»",
                 probabilita_dichiarata=None, impatto_dichiarato=None)
        partial(s)
        self.assertNotIn(True, ["NON_APPLICABILE:" in x for x in self.errs(s)])  # causa, effetto, wp, misure restano
        r["impatto_dichiarato"] = "alto"
        self.assertRejected(s, "NON_APPLICABILE: impatto_dichiarato null")

    def test_critical_risks_table_name_allowed(self):
        s = base(); s["fonti_da_consultare"][0]["descrizione"] = "tabella dei rischi critici della proposta"
        self.assertValid(s)


if __name__ == "__main__":
    unittest.main()
