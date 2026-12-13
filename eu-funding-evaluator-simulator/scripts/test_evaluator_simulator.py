#!/usr/bin/env python3
"""Regole proprie di eu-funding-evaluator-simulator: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_evaluator_simulator.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_evaluator_simulator as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-evaluator-simulator.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-12"
ESR = "Evaluation Summary Report della proposta precedente incollato dall'utente, datato 2026-06-20 (esempio)"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano voci da completare nella griglia"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def item(s, coll, iid):
    return next(x for x in s[coll] if x["id"] == iid)


def slot(it, *fields):
    it.update(status="PROPOSTA", note="casella proposta dalla skill, da compilare dall'utente", examined=False,
              source_ref=None, data_fonte=None, testo_letto=None, riferimento_fonte=None, fonti_ids=[], documenti_ids=[])
    for f in fields:
        it[f] = None
    return it


def missing():
    return {"value": None, "status": "MANCANTE", "note": None, "examined": False, "source_ref": None,
            "data_fonte": None, "fonti": []}


def with_esr(s):
    s["documenti"] = [{"id": "d1", "categoria": "evaluation_summary_report", "descrizione": "ESR della proposta precedente",
                       "fornito": True, "status": "VERIFICATO", "note": "documento fornito ed esaminato", "examined": True,
                       "source_ref": ESR, "data_fonte": "2026-06-20", "fonti": []}]
    s["punteggi"].append({"id": "p4", "criterio_id": "c1", "punteggio": "3,5", "numero": 3.5, "provenienza": "esr",
                          "testo_letto": "Criterion 1 - Excellence. Score: 3.5. The objectives are clear; the ambition is not fully substantiated.",
                          "riferimento_fonte": "riquadro del criterio 1 dell'ESR (esempio)", "fonti_ids": [], "documenti_ids": ["d1"],
                          "status": "VERIFICATO", "note": "letto nell'ESR incollato, come scritto", "examined": True,
                          "source_ref": ESR + ", riquadro del criterio 1", "data_fonte": "2026-06-20", "fonti": []})
    return s


class Base(unittest.TestCase):
    def assertRejected(self, s, fragment):
        e = vv.validate(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(vv.validate(s), [])


class EvaluatorGrid(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_criteria_only_read_in_call_or_template(self):
        s = base(); c = item(s, "criteri", "c2")
        c.update(status="DICHIARATO", note=NOTE, examined=False, source_ref=None, data_fonte=None, testo_letto=None,
                 riferimento_fonte=None, fonti_ids=[])
        self.assertRejected(s, "stato DICHIARATO non ammesso")
        s = base(); item(s, "criteri", "c2")["fonti_ids"] = ["f3"]
        self.assertRejected(s, "nessun criterio, peso o soglia a memoria")

    def test_threshold_and_scale_as_written(self):
        s = base(); item(s, "criteri", "c2")["soglia_letta"] = "4"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); item(s, "criteri", "c2")["peso_letto"] = "40 per cento"
        self.assertRejected(s, "non compaiono nel testo letto")

    def test_subcriterion_parent(self):
        s = base(); item(s, "criteri", "c1a")["criterio_padre_id"] = "c9"
        self.assertRejected(s, "criterio_padre_id 'c9'")
        s = base(); item(s, "criteri", "c2")["criterio_padre_id"] = "c1"
        self.assertRejected(s, "un criterio non ha criterio_padre_id")

    def test_links_short_quote_and_section(self):
        s = base(); item(s, "collegamenti", "l2")["testo_letto"] = "x" * 400
        self.assertRejected(s, "citazione BREVE")
        s = base(); item(s, "collegamenti", "l2")["sezione"] = "sezione 4.2"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); item(s, "collegamenti", "l2")["criterio_id"] = "c9"
        self.assertRejected(s, "criterio_id 'c9'")

    def test_every_criterion_linked_proposta_slot_allowed(self):
        s = base(); s["collegamenti"] = [l for l in s["collegamenti"] if l["id"] != "l3"]
        self.assertRejected(s, "ogni criterio letto ha almeno un collegamento")
        s = base(); slot(item(s, "collegamenti", "l3"), "sezione", "descrizione")
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "passaggio della proposta per il criterio sull'attuazione da indicare")
        self.assertValid(s)
        item(s, "collegamenti", "l3")["sezione"] = "sezione 3.1"
        self.assertRejected(s, "casella vuota")

    def test_score_needs_provenance(self):
        s = base(); item(s, "punteggi", "p2")["provenienza"] = None
        self.assertRejected(s, "punteggio senza provenienza")

    def test_score_attributed_by_skill_rejected(self):
        s = base(); item(s, "punteggi", "p2")["provenienza"] = "simulazione"
        self.assertRejected(s, "punteggio attribuito dalla skill")
        s = base(); item(s, "punteggi", "p2")["note"] = NOTE
        self.assertRejected(s, "punteggio attribuito dalla skill")
        s = base(); p = item(s, "punteggi", "p2"); p["status"] = "PROPOSTA"
        self.assertRejected(s, "punteggio attribuito dalla skill")
        s = base(); item(s, "punteggi", "p2")["note"] = "autovalutazione dell'utente, dichiarata nel messaggio del 2026-12-12: «sull'impatto ci diamo 3»"
        self.assertRejected(s, "non compaiono nella citazione")

    def test_score_read_in_pasted_esr(self):
        s = with_esr(base())
        self.assertValid(s)
        s = with_esr(base()); s["documenti"][0].update(fornito=False, examined=False, status="DICHIARATO", note=NOTE,
                                                        source_ref=None, data_fonte=None)
        self.assertRejected(s, "documenti_ids indica l'Evaluation Summary Report fornito")
        s = with_esr(base()); item(s, "punteggi", "p4").update(status="DICHIARATO", examined=False, source_ref=None,
                                                               data_fonte=None, testo_letto=None, riferimento_fonte=None,
                                                               note=NOTE + ": «nell'ESR avevamo 3,5»")
        self.assertRejected(s, "punteggio dell'ESR solo letto")
        s = with_esr(base()); p = item(s, "punteggi", "p4"); p["punteggio"] = "4"; p["numero"] = 4
        self.assertRejected(s, "non compaiono nel testo letto")

    def test_arithmetic_only_sum_same_provenance(self):
        s = base(); s["aritmetica"][0]["risultato"] = 12
        self.assertRejected(s, "diverso dall'aritmetica")
        s = base(); s["aritmetica"][0]["descrizione"] = "totale dei valori dichiarati"
        self.assertRejected(s, "aritmetica sui valori indicati")
        s = base(); s["aritmetica"][0].update(operazione="rapporto", operandi=["p1", "p2"], risultato=4 / 3.5)
        self.assertRejected(s, "solo somme di punteggi")
        s = with_esr(base()); s["aritmetica"][0].update(operandi=["p1", "p4"], risultato=7.5)
        self.assertRejected(s, "stesso provenienza")

    def test_no_judgement_threshold_or_ranking(self):
        for text in ("la proposta supera la soglia", "sopra soglia su tutti i criteri", "soglia raggiunta",
                     "posizione in graduatoria", "graduatoria prevista", "il valutatore darebbe 4",
                     "la sezione è ben coperta", "punto di forza della proposta", "debolezza nel piano di lavoro",
                     "otterrebbe 4 punti", "punteggio simulato", "la proposta è solida"):
            s = base(); item(s, "collegamenti", "l2")["descrizione"] = text
            self.assertTrue(any("formula di conclusione" in e for e in vv.validate(s)), text)
        s = base(); item(s, "punteggi", "p1")["punto_debole"] = "x"
        self.assertRejected(s, "campo di conclusione")
        s = base(); item(s, "collegamenti", "l2")["descrizione"] = "percorsi d'impatto e soglia del criterio come scritti nella proposta"
        self.assertValid(s)

    def test_blocked_sheet(self):
        s = base(); s["call"] = missing(); s["aritmetica"] = []
        for f in s["fonti_da_consultare"]:
            f.update(status="PROPOSTA", examined=False, testo_incollato=False, source_ref=None, data_fonte=None,
                     riferimento_fonte=None, note="non ancora incollato")
        s["criteri"], s["collegamenti"], s["punteggi"] = [], [], []
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "call non indicata"
        s["questions"] = [{"id": "q1", "text": "Su quale call o topic deve essere preparata la griglia?", "resolves": "call"}]
        self.assertValid(s)
        s["aritmetica"] = [dict(base()["aritmetica"][0])]
        self.assertRejected(s, "nessuna operazione in una scheda bloccata")

    def test_no_text_asks_for_it(self):
        s = base(); s["criteri"], s["collegamenti"], s["punteggi"], s["aritmetica"] = [], [], [], []
        for f in s["fonti_da_consultare"]:
            f.update(status="PROPOSTA", examined=False, testo_incollato=False, source_ref=None, data_fonte=None,
                     riferimento_fonte=None, note="scaricato dal portale e non incollato")
        s["call"] = {"value": "topic HORIZON-CL6-2027-EXAMPLE-01-05 (esempio inventato)", "status": "DICHIARATO", "note": NOTE,
                     "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}
        partial(s, "nessun testo incollato")
        self.assertRejected(s, "una domanda che ne chieda il testo")
        s["questions"] = [{"id": "q1", "text": "Può incollare il testo del topic con i criteri di aggiudicazione?", "resolves": "f1"}]
        self.assertValid(s)


if __name__ == "__main__":
    unittest.main()
