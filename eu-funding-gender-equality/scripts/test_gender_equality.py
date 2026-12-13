#!/usr/bin/env python3
"""Regole proprie di eu-funding-gender-equality: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_gender_equality.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_gender_equality as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-gender-equality.json").read_text(encoding="utf-8"))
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


class GenderEquality(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_requirements_only_read(self):
        s = base(); declared(item(s, "requisiti_gep", "r1"))
        self.assertRejected(s, "stato DICHIARATO non ammesso")

    def test_declared_evidence_stays_open(self):
        s = base(); declared(item(s, "evidenze_gep", "e2"))
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "evidenza dichiarata in chat")
        s["questions"] = [{"id": "q1", "text": "Può fornire il documento che assegna le risorse al piano?", "resolves": "e2"}]
        self.assertValid(s)

    def test_declared_gender_dimension_closes(self):
        s = base(); self.assertEqual(item(s, "dimensione_di_genere", "g2")["status"], "DICHIARATO")
        self.assertValid(s)
        item(s, "dimensione_di_genere", "g2")["note"] = None
        self.assertRejected(s, "DICHIARATO richiede una nota")

    def test_requirement_links(self):
        s = base(); item(s, "evidenze_gep", "e1")["requisiti_ids"] = ["r9"]
        self.assertRejected(s, "requisiti_ids 'r9'")

    def test_no_people_statistics(self):
        for path_set in (lambda t: item(t, "dimensione_di_genere", "g2").update(
                             note="dichiarato nel messaggio dell'utente del 2027-06-10: «abbiamo 42 ricercatrici su 100»"),
                         lambda t: item(t, "evidenze_gep", "e3").update(descrizione="raccolta dei dati: 38% donne nel personale"),
                         lambda t: t.update(request_summary="GEP con 12 donne e 30 uomini")):
            s = base(); path_set(s)
            self.assertRejected(s, "statistica su persone")
        s = base(); item(s, "requisiti_gep", "r4")["testo_letto"] = "Almeno il 40% dei membri dei comitati appartiene al genere sottorappresentato."
        self.assertValid(s)
        s = base(); item(s, "evidenze_gep", "e3")["source_ref"] += ", sezione 3 sul personale"
        self.assertValid(s)

    def test_no_gep_conclusion(self):
        def set_descr(t, text): item(t, "evidenze_gep", "e1")["descrizione"] = text
        self.assertFormulaRejected(base(), set_descr, (
            "GEP idoneo", "il GEP è valido", "piano per la parità di genere completo", "requisito GEP soddisfatto",
            "l'università rispetta i requisiti del GEP", "dimensione di genere non rilevante",
            "l'ente è esente dal GEP", "il GEP non si applica", "in sostanza è a posto"))
        s = base(); item(s, "evidenze_gep", "e1")["idoneita_gep"] = "x"
        self.assertRejected(s, "campo di conclusione")
        s = base(); item(s, "requisiti_gep", "r1")["descrizione"] = "enti a cui si applica il requisito del piano, come scritto"
        self.assertValid(s)

    def test_not_applicable_needs_user_declaration(self):
        s = base(); e = item(s, "evidenze_gep", "e4")
        e.update(status="NON_APPLICABILE", data_fonte=None, note="formazione non prevista per questo ente")
        self.assertRejected(s, "NON_APPLICABILE solo per un'assenza dichiarata")
        e["note"] = "l'utente dichiara nel messaggio del 2027-06-10 che il piano di formazione separato non esiste"
        self.assertValid(s)

    def test_no_text_asks_for_it(self):
        s = unpasted(base()); s["requisiti_gep"] = []; s["documenti"] = []
        s["evidenze_gep"] = [declared(item(base(), "evidenze_gep", "e1"), requisiti_ids=[])]
        s["dimensione_di_genere"] = [item(base(), "dimensione_di_genere", "g2")]
        partial(s, "call non incollata")
        s["questions"] = [{"id": "q1", "text": "Può incollare gli allegati generali del work programme sul GEP?", "resolves": "f1"}]
        self.assertValid(s)
        s["questions"] = []
        self.assertRejected(s, "una domanda che ne chieda il testo")

    def test_empty_evidence_register_open(self):
        s = base(); s["evidenze_gep"] = []
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "nessuna evidenza del GEP")
        s["questions"] = [{"id": "q1", "text": "Quali documenti del piano può fornire?", "resolves": "evidenze_gep"}]
        self.assertValid(s)


if __name__ == "__main__":
    unittest.main()
