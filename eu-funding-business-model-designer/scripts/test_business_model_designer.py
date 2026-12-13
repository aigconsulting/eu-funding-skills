#!/usr/bin/env python3
"""Regole proprie di eu-funding-business-model-designer: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_business_model_designer.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_business_model_designer as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-business-model-designer.json").read_text(encoding="utf-8"))


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano elementi del modello da completare"):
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


class BusinessModel(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_numbers_as_said_or_written(self):
        s = base(); item(s, "elementi", "e4")["descrizione"] = "quota annuale di 150 euro per azienda aderente dal terzo anno"
        self.assertRejected(s, "non compaiono")
        s = base(); item(s, "elementi", "e3")["descrizione"] = "tecnici di campo della cooperativa durante 4 visite l'anno"
        self.assertRejected(s, "non compaiono nella citazione")
        s = base(); item(s, "elementi", "e4")["descrizione"] = "quota annuale di 120 euro per azienda aderente"
        self.assertValid(s)

    def test_element_enum(self):
        s = base(); item(s, "elementi", "e6")["elemento"] = "quota_di_mercato_raggiungibile"
        self.assertTrue(vv.validate(s))
        s = base(); item(s, "elementi", "e6")["elemento"] = "fornitori"
        self.assertRejected(s, "elemento 'fornitori' non ammesso")
        s = base(); item(s, "elementi", "e6")["elemento"] = "altro"
        self.assertValid(s)

    def test_base_elements_slots(self):
        s = base(); e = item(s, "elementi", "e5")
        e.update(status="PROPOSTA", note="casella proposta dalla skill, da compilare dall'utente", examined=False,
                 source_ref=None, data_fonte=None, testo_letto=None, riferimento_fonte=None, fonti_ids=[], documenti_ids=[],
                 descrizione=None, segmento=None)
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "costi da indicare")
        self.assertValid(s)
        e["descrizione"] = "costi del personale tecnico"
        self.assertRejected(s, "casella vuota")
        s = partial(base(), "costi non indicati"); s["elementi"] = [x for x in s["elementi"] if x["elemento"] != "costi"]
        self.assertRejected(s, "mancano: costi")

    def test_no_market_estimates_or_sustainability_judgement(self):
        for text in ("mercato di 2 miliardi stimato", "TAM europeo", "quota di mercato raggiungibile", "punto di pareggio",
                     "prezzo di mercato", "ricavi attesi crescenti", "il modello è economicamente sostenibile",
                     "servizio redditizio", "domanda validata dagli agricoltori"):
            s = base(); item(s, "elementi", "e6")["descrizione"] = text
            self.assertTrue(any("formula di conclusione" in e for e in vv.validate(s)), text)
        s = base(); item(s, "elementi", "e4")["ricavi_stimati"] = 100
        self.assertRejected(s, "campo di conclusione")
        s = base(); item(s, "elementi", "e6")["descrizione"] = "Università di Esempio, partner per i modelli di bilancio idrico"
        self.assertValid(s)


if __name__ == "__main__":
    unittest.main()
