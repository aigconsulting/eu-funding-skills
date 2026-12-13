#!/usr/bin/env python3
"""Regole proprie di eu-funding-audit-readiness: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_audit_readiness.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_audit_readiness as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-audit-readiness.json").read_text(encoding="utf-8"))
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


class AuditReadiness(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_no_data_blocks(self):
        s = unpasted(base()); s["evidenze"] = []; s["documenti"] = []
        s["progetto"] = missing(); s["controllo"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "manca il progetto sottoposto al controllo"
        s["refused"] = [{"request": "«siamo pronti per l'audit?»", "reason": "giudizio di prontezza per l'audit: la skill elenca le evidenze, non le giudica"}]
        s["questions"] = [{"id": "q1", "text": "Quale progetto deve coprire la lista?", "resolves": "progetto"}]
        self.assertValid(s)

    def test_auditor_request_declared_stays_open(self):
        s = base(); e = declared(item(s, "evidenze", "e2"), disponibilita=None)
        e["note"] = "riferito dall'utente nel messaggio del 2029-02-14: l'auditor ci ha detto «portate le fatture»"
        partial(s, "richiesta dell'auditor riferita dall'utente")
        s["documenti"] = [d for d in s["documenti"] if d["id"] != "d2"]
        s["questions"] = [{"id": "q1", "text": "Può incollare il punto della lettera dell'auditor sulle fatture?", "resolves": "e2"}]
        self.assertValid(s)
        e.update(status="VERIFICATO")
        self.assertRejected(s, "VERIFICATO richiede una fonte esaminata")

    def test_availability_rules(self):
        s = base(); item(s, "evidenze", "e1")["documenti_ids"] = []
        self.assertRejected(s, "documento_fornito: documenti_ids indica il documento fornito")
        s = base(); item(s, "evidenze", "e3")["note"] = "letto nella lettera incollata"
        self.assertRejected(s, "la nota cita il messaggio")
        s = base(); item(s, "evidenze", "e3")["disponibilita"] = None
        self.assertRejected(s, "COMPLETO incompatibile")
        s = base(); item(s, "evidenze", "e3")["disponibilita"] = "pronta"
        self.assertRejected(s, "disponibilita 'pronta' non ammesso")

    def test_cited_document_not_provided(self):
        s = base(); d = item(s, "documenti", "d2")
        d.update(fornito=False, status="DICHIARATO", note="dichiarato nel messaggio dell'utente del 2029-02-14",
                 examined=False, source_ref=None, data_fonte=None)
        item(s, "evidenze", "e2").update(disponibilita="dichiarato_disponibile",
                                         note="disponibilità dichiarata nel messaggio dell'utente del 2029-02-14")
        partial(s, "fattura citata e non fornita")
        s["questions"] = [{"id": "q1", "text": "Può fornire la fattura delle attrezzature?", "resolves": "d2"}]
        self.assertValid(s)
        d.update(status="VERIFICATO")
        self.assertRejected(s, "non può essere esaminato né VERIFICATO")

    def test_no_readiness_or_correction_risk(self):
        def set_note(t, text): item(t, "evidenze", "e1")["note"] = text
        self.assertFormulaRejected(base(), set_note, (
            "siete pronti per l'audit", "l'audit sarà superato", "evidenza sufficiente", "documentazione completa",
            "rischio di rettifica contenuto", "tasso di errore stimato", "registro adeguato", "nessun rilievo atteso"))
        s = base(); item(s, "evidenze", "e1")["esito_audit"] = "positivo"
        self.assertRejected(s, "campo di conclusione")

    def test_not_applicable_by_declaration(self):
        s = base(); e = item(s, "evidenze", "e4")
        e.update(status="NON_APPLICABILE", disponibilita=None, documenti_ids=[],
                 note="l'utente dichiara nel messaggio del 2029-02-14 che il progetto non ha pubblicazioni")
        s["documenti"] = [d for d in s["documenti"] if d["id"] != "d3"]
        self.assertValid(s)
        e["disponibilita"] = "dichiarato_disponibile"
        self.assertRejected(s, "NON_APPLICABILE: disponibilita null")

    def test_conflict_between_ga_and_request(self):
        s = base(); e = item(s, "evidenze", "e1")
        e.update(status="CONFLITTO_FONTI", note="Grant Agreement e lettera dell'auditor chiedono registrazioni diverse",
                 examined=True, source_ref="Grant Agreement, articolo 20, e lettera dell'auditor, punto 2 (esempio)",
                 data_fonte=None, testo_letto=None, riferimento_fonte=None, fonti_ids=["f1", "f3"],
                 fonti=[{"source_ref": "Grant Agreement, articolo 20", "examined": True, "data_fonte": "2027-03-15", "riportato": "registrazioni delle ore"},
                        {"source_ref": "lettera dell'auditor, punto 2", "examined": True, "data_fonte": "2029-02-10", "riportato": "dichiarazioni mensili firmate"}])
        partial(s, "evidenza sulle ore in conflitto")
        s["questions"] = [{"id": "q1", "text": "Quale dei due testi fa fede per le registrazioni delle ore?", "resolves": "e1"}]
        self.assertValid(s)

    def test_area_closed_list(self):
        s = base(); item(s, "evidenze", "e1")["area"] = "area_critica"
        self.assertRejected(s, "area 'area_critica' non ammesso")


if __name__ == "__main__":
    unittest.main()
