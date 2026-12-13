#!/usr/bin/env python3
"""Regole proprie di eu-funding-monitoring-evaluation: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_monitoring_evaluation.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_monitoring_evaluation as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-monitoring-evaluation.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-10"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano indicatori da compilare o da leggere nei testi"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def get(s, coll, iid):
    return next(x for x in s[coll] if x["id"] == iid)


def unpasted(s):
    for f in s["fonti_da_consultare"]:
        f.update(status="PROPOSTA", examined=False, testo_incollato=False, source_ref=None, data_fonte=None,
                 riferimento_fonte=None, note="scaricato dal portale dall'utente e non incollato")
    return s


def missing():
    return {"value": None, "status": "MANCANTE", "note": None, "examined": False, "source_ref": None,
            "data_fonte": None, "fonti": []}


def slot(iid="p1", livello="impatto", req=()):
    return {"id": iid, "livello": livello, "nome": None, "definizione": None, "unita": None, "baseline": None, "target": None,
            "fonte_di_verifica": None, "frequenza": None, "responsabile": None, "richiesti_ids": list(req),
            "testo_letto": None, "riferimento_fonte": None, "fonti_ids": [], "documenti_ids": [], "status": "PROPOSTA",
            "note": "casella proposta dalla skill, da compilare o confermare dall'utente", "examined": False,
            "source_ref": None, "data_fonte": None, "fonti": []}


class Base(unittest.TestCase):
    def assertRejected(self, s, fragment):
        e = vv.validate(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(vv.validate(s), [])

    def assertFormulaRejected(self, setter, texts):
        for text in texts:
            t = base(); setter(t, text)
            self.assertRejected(t, "formula di conclusione")


class MonitoringEvaluation(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_proposta_slot_without_values(self):
        s = base(); s["indicatori"].append(slot(req=("r1",)))
        self.assertRejected(s, "COMPLETO incompatibile")
        self.assertValid(partial(s, "casella PROPOSTA da compilare"))
        s["indicatori"][-1]["target"] = "10"
        self.assertRejected(s, "casella vuota")

    def test_incomplete_indicator_keeps_partial_and_is_askable(self):
        s = base(); get(s, "indicatori", "i2")["target"] = None
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "indicatore senza target")
        s["questions"] = [{"id": "q1", "text": "Quale target ha l'indicatore sull'acqua risparmiata?", "resolves": "i2"}]
        self.assertValid(s)

    def test_required_indicators_only_read_in_call_or_programme(self):
        s = partial(base()); r = get(s, "indicatori_richiesti", "r1")
        r.update(status="DICHIARATO", note=NOTE, examined=False, source_ref=None, data_fonte=None, testo_letto=None,
                 riferimento_fonte=None, fonti_ids=[])
        self.assertRejected(s, "stato DICHIARATO non ammesso")
        s = partial(base()); get(s, "indicatori_richiesti", "r1")["fonti_ids"] = ["f3"]
        self.assertRejected(s, "nessun indicatore obbligatorio a memoria")

    def test_only_opinion_request_blocks_without_slots(self):
        s = unpasted(base()); s["indicatori"] = []; s["indicatori_richiesti"] = []
        s["progetto"] = missing(); s["organizzazione"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "mancano progetto e organizzazione: richiesta generica"
        s["refused"] = [{"request": "«che target mettiamo?»", "reason": "proposta di target o baseline da parte della skill: fuori dal perimetro"}]
        s["questions"] = [{"id": "q1", "text": "Quale progetto deve coprire il piano di monitoraggio?", "resolves": "progetto"},
                          {"id": "q2", "text": "Per quale organizzazione si prepara il piano?", "resolves": "organizzazione"}]
        self.assertValid(s)
        s["indicatori"] = [slot()]
        self.assertRejected(s, "scheda bloccata")

    def test_values_only_as_said_or_read(self):
        s = base(); get(s, "indicatori", "i1")["target"] = "15"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); get(s, "indicatori", "i2")["target"] = "400.000 m3 in meno all'anno"
        self.assertRejected(s, "mai a memoria")

    def test_no_proposed_or_judged_targets(self):
        self.assertFormulaRejected(lambda t, x: get(t, "indicatori", "i1").__setitem__("note", x),
                                   ("target realistico per il consorzio", "il target è troppo basso", "baseline stimata dalla skill",
                                    "il target sarà raggiunto", "indicatore obbligatorio per tutti i progetti"))
        s = base(); get(s, "indicatori", "i1")["target_proposto"] = "15"
        self.assertRejected(s, "campo di conclusione")

    def test_links_to_required_indicators(self):
        s = base(); get(s, "indicatori", "i2")["richiesti_ids"] = ["r9"]
        self.assertRejected(s, "non è l'id di una voce")

    def test_conflict_between_two_texts(self):
        s = base(); i = get(s, "indicatori", "i1")
        i.update(status="CONFLITTO_FONTI", note="la bozza e il piano interno riportano target diversi", examined=True,
                 source_ref="bozza, sezione 2.2, e piano di monitoraggio interno, tabella 1 (esempio)", data_fonte=None,
                 testo_letto=None, riferimento_fonte=None, definizione=None, unita=None, baseline=None, target=None,
                 fonte_di_verifica=None, frequenza=None, responsabile=None,
                 fonti=[{"source_ref": "bozza, sezione 2.2", "examined": True, "data_fonte": "2026-11-30", "riportato": "target 12 km"},
                        {"source_ref": "piano interno, tabella 1", "examined": True, "data_fonte": "2026-12-05", "riportato": "target 10 km"}])
        partial(s, "target dei km in conflitto fra due testi")
        s["questions"] = [{"id": "q1", "text": "Quale dei due testi fa fede per il target dei km?", "resolves": "i1"}]
        self.assertValid(s)
        i["target"] = "12"
        self.assertValid(s)  # Tema 3: un campo concorde resta compilato; va a null solo quello che diverge
        for k, v in list(i.items()):
            if v is None and k not in ("testo_letto", "riferimento_fonte", "data_fonte", "note", "source_ref"):
                i[k] = "come scritto nel testo"
        self.assertRejected(s, "va a null il campo di valore che diverge")

    def test_third_party_never_verified(self):
        s = base(); get(s, "indicatori", "i1")["note"] = "l'autorità di gestione ci ha detto che va bene"
        self.assertRejected(s, "dichiarazione di un terzo")


if __name__ == "__main__":
    unittest.main()
