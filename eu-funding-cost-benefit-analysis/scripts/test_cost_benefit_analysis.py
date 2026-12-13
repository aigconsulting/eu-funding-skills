#!/usr/bin/env python3
"""Regole proprie di eu-funding-cost-benefit-analysis: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_cost_benefit_analysis.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_cost_benefit_analysis as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-cost-benefit-analysis.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-12"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano voci da completare nel registro"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def item(s, coll, iid):
    return next(x for x in s[coll] if x["id"] == iid)


def declared(it, quote=None, **kw):
    it.update(status="DICHIARATO", note=NOTE + (f": «{quote}»" if quote else ""), examined=False, source_ref=None,
              data_fonte=None, testo_letto=None, riferimento_fonte=None, fonti_ids=[], documenti_ids=[], **kw)
    return it


def slot(it, *fields):
    it.update(status="PROPOSTA", note="casella proposta dalla skill, da compilare dall'utente", examined=False,
              source_ref=None, data_fonte=None, testo_letto=None, riferimento_fonte=None, fonti_ids=[], documenti_ids=[])
    for f in fields:
        it[f] = None
    return it


class Base(unittest.TestCase):
    def assertRejected(self, s, fragment):
        e = vv.validate(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(vv.validate(s), [])


class CostBenefit(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_discount_rate_never_from_memory(self):
        s = base(); declared(item(s, "parametri", "p2"))
        self.assertRejected(s, "non compaiono nella citazione")
        s = base(); declared(item(s, "parametri", "p2"), quote="usiamo il 3% in termini reali")
        self.assertValid(s)
        s = base(); item(s, "parametri", "p2")["valore"] = "4% in termini reali"
        self.assertRejected(s, "non compaiono nel testo letto")

    def test_parameter_slots_and_required_set(self):
        s = base(); s["parametri"] = [p for p in s["parametri"] if p["parametro"] != "tasso_di_sconto"]
        self.assertRejected(s, "mancano: tasso_di_sconto")
        s = base(); slot(item(s, "parametri", "p2"), "valore")
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "tasso di sconto da indicare dall'utente o da leggere nelle linee guida")
        self.assertValid(s)
        item(s, "parametri", "p2")["valore"] = "3% in termini reali"
        self.assertRejected(s, "casella vuota")

    def test_same_parameter_twice_is_conflict(self):
        s = base(); p = copy.deepcopy(item(s, "parametri", "p4")); p["id"] = "p5"; s["parametri"].append(p)
        self.assertRejected(s, "è già registrato")

    def test_items_as_written_or_said(self):
        s = base(); item(s, "voci", "v1")["importo"] = "EUR 4.500.000"; item(s, "voci", "v1")["numero"] = 4500000
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); item(s, "voci", "v3")["numero"] = 300000
        self.assertRejected(s, "non compare nel valore scritto")
        s = base(); declared(item(s, "voci", "v3"))
        self.assertRejected(s, "non compaiono nella citazione")
        s = base(); item(s, "voci", "v1")["unita"] = "dollari"
        self.assertRejected(s, "unita 'dollari' non ammessa")

    def test_arithmetic_shown_as_such_never_an_indicator(self):
        s = base(); s["aritmetica"][0]["risultato"] = 260000
        self.assertRejected(s, "diverso dall'aritmetica")
        s = base(); s["aritmetica"][0]["descrizione"] = "aritmetica sui valori letti: VAN semplificato"
        self.assertRejected(s, "non la presenta come indicatore")
        s = base(); s["aritmetica"][0].update(operazione="prodotto", operandi=["v3", "p2"], risultato=9300)
        self.assertRejected(s, "nessuna attualizzazione")
        s = base(); s["aritmetica"][0].update(operazione="somma", operandi=["v1", "v3"], risultato=4510000)
        self.assertRejected(s, "stesso tipo")
        s = base(); s["aritmetica"][0].update(operazione="somma", operandi=["v1", "v2"], risultato=4260000,
                                              descrizione="aritmetica sui valori letti: somma degli importi come scritti")
        self.assertValid(s)

    def test_no_conclusions_or_invented_sensitivity(self):
        for text in ("il VAN è positivo", "ENPV pari a 1,2 milioni", "rapporto benefici/costi superiore a 1",
                     "il progetto è socialmente desiderabile", "i benefici superano i costi", "scenario pessimistico",
                     "la sensitività mostra che regge", "valore di switching del beneficio", "tasso di sconto standard UE",
                     "flussi attualizzati al 3", "investimento economicamente giustificato"):
            s = base(); item(s, "voci", "v4")["descrizione"] = text
            self.assertTrue(any("formula di conclusione" in e for e in vv.validate(s)), text)
        s = base(); item(s, "voci", "v4")["analisi_sensitivita"] = "x"
        self.assertRejected(s, "campo di conclusione")
        s = base(); item(s, "parametri", "p3")["valore"] = "analisi economica con ENPV, ERR e rapporto B/C come scritti"
        item(s, "parametri", "p3")["testo_letto"] += " Indicatori: ENPV, ERR e rapporto B/C."
        self.assertValid(s)

    def test_needs_costs_and_benefits(self):
        s = base(); s["voci"] = [v for v in s["voci"] if v["tipo"] == "costo"]; s["aritmetica"] = []
        self.assertRejected(s, "nessuna voce di beneficio")
        partial(s, "nessuna voce di beneficio indicata")
        self.assertValid(s)

    def test_not_applicable_source_needs_declaration(self):
        s = base(); f = item(s, "fonti_da_consultare", "f1")
        f.update(status="NON_APPLICABILE", testo_incollato=False, examined=False, source_ref=None, data_fonte=None,
                 riferimento_fonte=None, note="avviso generico")
        self.assertRejected(s, "NON_APPLICABILE solo per un'assenza dichiarata")
        f["note"] = "l'utente dichiara nel messaggio del 2026-12-12 che l'avviso non chiede l'analisi"
        self.assertValid(s)


if __name__ == "__main__":
    unittest.main()
