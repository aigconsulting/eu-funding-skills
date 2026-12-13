#!/usr/bin/env python3
"""Regole proprie di eu-funding-policy-alignment: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_policy_alignment.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_policy_alignment as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-policy-alignment.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-12"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano collegamenti da completare"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def item(s, coll, iid):
    return next(x for x in s[coll] if x["id"] == iid)


class Base(unittest.TestCase):
    def assertRejected(self, s, fragment):
        e = vv.validate(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(vv.validate(s), [])


class PolicyAlignment(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_policies_only_read_never_from_memory(self):
        s = base(); p = item(s, "politiche", "p2")
        p.update(status="DICHIARATO", note=NOTE, examined=False, source_ref=None, data_fonte=None, testo_letto=None,
                 riferimento_fonte=None, fonti_ids=[])
        self.assertRejected(s, "stato DICHIARATO non ammesso")
        s = base(); item(s, "politiche", "p1")["fonti_ids"] = ["f4"]
        self.assertRejected(s, "nessuna politica o target UE a memoria")
        s = base(); item(s, "politiche", "p1")["nome"] = "European Green Deal, riduzione del 55 per cento entro il 2030"
        self.assertRejected(s, "non compaiono nel testo letto")

    def test_link_points_to_policy_with_passage(self):
        s = base(); item(s, "collegamenti", "c1")["politica_id"] = "p9"
        self.assertRejected(s, "politica_id 'p9'")
        s = base(); item(s, "collegamenti", "c1")["passaggio"] = None
        self.assertRejected(s, "riporta il passaggio del progetto")
        s = base(); item(s, "collegamenti", "c1")["sezione"] = "sezione 3.4"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); item(s, "collegamenti", "c2")["note"] = NOTE
        self.assertRejected(s, "non compaiono nella citazione")

    def test_every_policy_linked_proposta_slot(self):
        s = base(); s["collegamenti"] = [l for l in s["collegamenti"] if l["id"] != "c2"]
        self.assertRejected(s, "ogni politica letta ha almeno un collegamento")
        s = base(); item(s, "collegamenti", "c2").update(status="PROPOSTA", note="casella proposta dalla skill, da compilare",
                                                        sezione=None, passaggio=None)
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "passaggio del progetto da indicare per la strategia di adattamento")
        self.assertValid(s)
        item(s, "collegamenti", "c2")["passaggio"] = "alberature urbane"
        self.assertRejected(s, "casella vuota")

    def test_one_policy_one_item(self):
        s = base()
        p = copy.deepcopy(s["politiche"][0])
        p["id"] = "p99"
        s["politiche"].append(p)
        self.assertRejected(s, "una politica, una voce")
        s["politiche"][-1]["nome"] = "altra priorità come scritta"
        self.assertNotIn(True, ["una politica, una voce" in x for x in vv.validate(s)])

    def test_no_alignment_judgement(self):
        for text in ("forte allineamento con il Green Deal", "pienamente allineato alla strategia", "il progetto è coerente con la priorità",
                     "contribuisce in modo significativo all'adattamento", "risponde pienamente alle priorità del topic",
                     "allineamento diretto", "contributo rilevante"):
            s = base(); item(s, "politiche", "p2")["descrizione"] = text
            self.assertTrue(any("formula di conclusione" in e for e in vv.validate(s)), text)
        s = base(); item(s, "collegamenti", "c1")["grado_allineamento"] = "alto"
        self.assertRejected(s, "campo di conclusione")
        s = base(); item(s, "politiche", "p2")["descrizione"] = "priorità sull'adattamento delle città, come scritta nella strategia incollata"
        self.assertValid(s)

    def test_read_call_needs_policies(self):
        s = base(); s["politiche"], s["collegamenti"] = [], []
        self.assertRejected(s, "almeno una politica o priorità letta")

    def test_not_applicable_needs_user_declaration(self):
        s = base(); item(s, "fonti_da_consultare", "f2")["note"] = "work programme generico"
        self.assertRejected(s, "NON_APPLICABILE solo per un'assenza dichiarata")

    def test_no_text_asks_for_it(self):
        s = base(); s["politiche"], s["collegamenti"] = [], []
        for f in s["fonti_da_consultare"]:
            if f["status"] == "VERIFICATO":
                f.update(status="PROPOSTA", examined=False, testo_incollato=False, source_ref=None, data_fonte=None,
                         riferimento_fonte=None, note="scaricato dal portale e non incollato")
        partial(s, "nessun testo incollato")
        self.assertRejected(s, "una domanda che ne chieda il testo")
        s["questions"] = [{"id": "q1", "text": "Può incollare il testo del topic con le politiche citate?", "resolves": "f1"}]
        self.assertValid(s)


if __name__ == "__main__":
    unittest.main()
