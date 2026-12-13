#!/usr/bin/env python3
"""Regole proprie di eu-funding-innovation-assessment: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_innovation_assessment.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_innovation_assessment as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-innovation-assessment.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-12"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano voci da leggere nei testi"):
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


class Innovation(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_declared_reference_stays_open(self):
        s = base(); declared(item(s, "riferimenti", "r1"), quote="c'è l'articolo di Rossi del 2024 sui registratori acustici")
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "riferimento indicato dall'utente e non letto")
        s["questions"] = [{"id": "q1", "text": "Può incollare l'articolo di Rossi sui registratori acustici?", "resolves": "r1"}]
        self.assertValid(s)
        item(s, "riferimenti", "r1")["note"] = NOTE
        self.assertRejected(s, "non compaiono nella citazione")

    def test_trl_definition_only_read(self):
        s = base(); declared(item(s, "definizioni_trl", "d4"))
        self.assertRejected(s, "stato DICHIARATO non ammesso")
        s = base(); item(s, "definizioni_trl", "d4")["fonti_ids"] = ["f3"]
        self.assertRejected(s, "mai a memoria")
        s = base(); item(s, "definizioni_trl", "d4")["livello"] = "TRL 5"
        self.assertRejected(s, "non compaiono nel testo letto")

    def test_trl_level_as_said_without_definition(self):
        s = base(); item(s, "trl", "t1")["livello"] = "TRL 4 (validata in laboratorio)"
        self.assertRejected(s, "senza definizione")
        s = base(); declared(item(s, "trl", "t1"))
        self.assertRejected(s, "non compaiono nella citazione")
        s = base(); declared(item(s, "trl", "t1"), quote="oggi siamo a TRL 4")
        self.assertValid(s)
        s = base(); item(s, "trl", "t1")["numero"] = 5
        self.assertRejected(s, "non compare nel valore scritto")

    def test_trl_linked_to_same_level_definition(self):
        s = base(); item(s, "trl", "t1")["definizione_id"] = "d6"
        self.assertRejected(s, "riguarda un altro livello")
        s = base(); item(s, "trl", "t1")["definizione_id"] = None
        self.assertRejected(s, "TRL senza la definizione letta")
        partial(s, "definizione del livello di partenza da leggere")
        self.assertValid(s)

    def test_start_and_target_slots(self):
        s = base(); s["trl"] = [t for t in s["trl"] if t["fase"] != "arrivo"]
        self.assertRejected(s, "mancano: arrivo")
        s = base(); t = item(s, "trl", "t2")
        t.update(status="PROPOSTA", note="casella proposta dalla skill, da compilare dall'utente", examined=False, source_ref=None,
                 data_fonte=None, testo_letto=None, riferimento_fonte=None, fonti_ids=[], documenti_ids=[], livello=None,
                 numero=None, definizione_id=None)
        partial(s, "TRL di arrivo da indicare")
        self.assertValid(s)
        t["numero"] = 6
        self.assertRejected(s, "numero e definizione_id null")

    def test_no_novelty_judgement(self):
        for text in ("la soluzione è altamente innovativa", "va oltre lo stato dell'arte", "avanzamento significativo",
                     "novità assoluta sul mercato", "non esiste alcuna soluzione simile", "TRL 6 raggiunto nel pilota",
                     "il sistema sarà a TRL 6", "primo al mondo", "la differenza è rivoluzionaria"):
            s = base(); item(s, "riferimenti", "r2")["descrizione"] = text
            self.assertTrue(any("formula di conclusione" in e for e in vv.validate(s)), text)
        s = base(); item(s, "riferimenti", "r2")["grado_innovazione"] = "alto"
        self.assertRejected(s, "campo di conclusione")
        s = base(); item(s, "riferimenti", "r2")["descrizione"] = "brevetto sul rilevamento in fibra ottica, innovazione descritta nella proposta"
        self.assertValid(s)

    def test_no_references_keeps_partial(self):
        s = base(); s["riferimenti"] = []
        self.assertRejected(s, "nessun riferimento sullo stato dell'arte")
        partial(s, "stato dell'arte non indicato")
        s["questions"] = [{"id": "q1", "text": "Quali pubblicazioni, brevetti o progetti descrivono lo stato dell'arte?", "resolves": "riferimenti"}]
        self.assertValid(s)


if __name__ == "__main__":
    unittest.main()
