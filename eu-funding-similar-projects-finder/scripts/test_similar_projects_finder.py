#!/usr/bin/env python3
"""Regole proprie di eu-funding-similar-projects-finder: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_similar_projects_finder.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_similar_projects_finder as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-similar-projects-finder.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-18"


def base():
    return copy.deepcopy(EXAMPLE)


def item(s, iid):
    return next(x for x in s["progetti"] if x["id"] == iid)


def declared(it, quote):
    it.update(status="DICHIARATO", note=NOTE + f": «{quote}»", examined=False, source_ref=None, data_fonte=None,
              testo_letto=None, riferimento_fonte=None, fonti_ids=[], documenti_ids=[])
    for f in ("identificativo", "programma_o_fondo", "periodo", "importo", "beneficiario", "luogo", "sintesi"):
        it[f] = None
    return it


class Base(unittest.TestCase):
    def assertRejected(self, s, fragment):
        e = vv.validate(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(vv.validate(s), [])


class SimilarProjects(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_fields_as_written_never_from_memory(self):
        s = base(); item(s, "pr1")["importo"] = "125.000 euro"
        self.assertRejected(s, "non compaiono nel testo letto")

    def test_read_only_from_an_examined_sheet(self):
        s = base(); item(s, "pr1")["fonti_ids"] = []
        self.assertRejected(s, "nessun progetto, importo o beneficiario a memoria")

    def test_unlike_project_stays_with_its_idea(self):
        s = base(); item(s, "pr2")["spunto"] = None
        self.assertRejected(s, "un progetto diverso resta nel registro con lo spunto")

    def test_closeness_always_with_its_comparison(self):
        s = base(); item(s, "pr1")["confronto"] = "Simile."
        self.assertRejected(s, "la vicinanza porta il confronto")

    def test_closeness_values_are_closed(self):
        s = base(); item(s, "pr1")["vicinanza"] = "ottimo"
        self.assertRejected(s, "vicinanza 'ottimo' non ammesso")

    def test_declared_project_is_not_judged(self):
        s = base(); p = declared(item(s, "pr2"), "conosciamo anche il corso per addetti al confezionamento")
        self.assertRejected(s, "si giudica solo un progetto letto")
        p.update(vicinanza=None, confronto=None, spunto=None)
        s["outcome_reason"] = "restano progetti dichiarati da leggere nella loro scheda e la completezza della ricerca"
        self.assertEqual([e for e in vv.validate(s) if "vicinanza" in e or "giudica" in e or "spunto" in e], [])

    def test_groups_in_order(self):
        s = base(); s["progetti"].reverse()
        self.assertRejected(s, "ordine per gruppi")

    def test_no_funding_forecast_or_ranking(self):
        for text in ("Il vostro progetto sarà finanziato come questo.", "Progetto finanziabile con la stessa misura.",
                     "È il migliore fra quelli trovati, ampia probabilità."):
            s = base(); item(s, "pr1")["spunto"] = text
            self.assertRejected(s, "non prevede finanziamenti")

    def test_at_most_six_per_group(self):
        s = base(); s["progetti"] = [copy.deepcopy(s["progetti"][0]) for _ in range(7)] + [s["progetti"][1]]
        self.assertRejected(s, "al massimo 6 per gruppo")


if __name__ == "__main__":
    unittest.main(verbosity=1)
