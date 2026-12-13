#!/usr/bin/env python3
"""Regole proprie di eu-funding-project-intelligence: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_project_intelligence.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_project_intelligence as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-project-intelligence.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-12"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano progetti da leggere nelle schede"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def item(s, coll, iid):
    return next(x for x in s[coll] if x["id"] == iid)


def declared(it, quote=None):
    it.update(status="DICHIARATO", note=NOTE + (f": «{quote}»" if quote else ""), examined=False, source_ref=None,
              data_fonte=None, testo_letto=None, riferimento_fonte=None, fonti_ids=[], documenti_ids=[])
    return it


class Base(unittest.TestCase):
    def assertRejected(self, s, fragment):
        e = vv.validate(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(vv.validate(s), [])


class ProjectIntelligence(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_fields_as_written_never_from_memory(self):
        s = base(); item(s, "progetti", "pr1")["contributo_ue"] = "EUR 1.500.000"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); item(s, "progetti", "pr2")["identificativo"] = "101099998"
        self.assertRejected(s, "non compaiono nel testo letto")

    def test_read_only_from_pasted_sheet_or_export(self):
        s = base(); item(s, "progetti", "pr1")["fonti_ids"] = ["f3"]
        self.assertRejected(s, "nessun progetto, importo o partner a memoria")

    def test_declared_project_with_quote_stays_open(self):
        s = base(); p = declared(item(s, "progetti", "pr2"))
        for f in ("identificativo", "programma", "periodo", "contributo_ue", "costo_totale", "partecipanti", "sintesi"):
            p[f] = None
        self.assertRejected(s, "cita tra «…» le parole dell'utente")
        p["note"] = NOTE + ": «conosco REUSE-NET, ha preso quasi 5 milioni»"
        p["contributo_ue"] = "quasi 5 milioni"
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "progetto indicato dall'utente e non letto in una scheda")
        s["questions"] = [{"id": "q1", "text": "Può incollare la scheda CORDIS di REUSE-NET?", "resolves": "pr2"}]
        self.assertValid(s)
        p["contributo_ue"] = "EUR 4.980.000"
        self.assertRejected(s, "non compaiono nella citazione")

    def test_no_benchmark_or_quality_comparison(self):
        for text in ("benchmark dei contributi del settore", "progetto di successo", "fattori di successo del consorzio",
                     "il più innovativo dei due", "migliori progetti del settore", "media dei contributi", "in media 3 milioni",
                     "simile al vostro progetto", "best practice da imitare"):
            s = base(); item(s, "progetti", "pr1")["sintesi"] = text
            self.assertTrue(any("formula di conclusione" in e for e in vv.validate(s)), text)
        s = base(); item(s, "progetti", "pr1")["confronto_qualita"] = "alto"
        self.assertRejected(s, "campo di conclusione")
        s = base(); item(s, "progetti", "pr1")["sintesi"] = "riuso delle acque reflue depurate per l'irrigazione in due distretti, come scritto nella scheda"
        self.assertValid(s)

    def test_sheet_needed_for_complete(self):
        s = base(); s["progetti"] = []
        self.assertRejected(s, "nessun progetto incollato o dichiarato")
        s = base(); s["fonti_da_consultare"] = [f for f in s["fonti_da_consultare"] if f["categoria"] != "scheda_progetto_finanziato"]
        s["progetti"] = []
        self.assertRejected(s, "la scheda operativa elenca tutte le categorie")

    def test_scope_missing_blocks(self):
        s = base(); s["perimetro"] = {"value": None, "status": "MANCANTE", "note": None, "examined": False,
                                      "source_ref": None, "data_fonte": None, "fonti": []}
        for f in s["fonti_da_consultare"]:
            if f["status"] == "VERIFICATO":
                f.update(status="PROPOSTA", examined=False, testo_incollato=False, source_ref=None, data_fonte=None,
                         riferimento_fonte=None, note="non ancora incollata")
        s["progetti"] = []
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "perimetro della ricerca non indicato"
        self.assertRejected(s, "almeno una domanda")
        s["questions"] = [{"id": "q1", "text": "Su quale tema, call o programma deve essere preparato il registro?", "resolves": "perimetro"}]
        self.assertValid(s)


if __name__ == "__main__":
    unittest.main()
