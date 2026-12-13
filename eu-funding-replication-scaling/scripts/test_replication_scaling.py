#!/usr/bin/env python3
"""Regole proprie di eu-funding-replication-scaling: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_replication_scaling.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_replication_scaling as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-replication-scaling.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-12"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano condizioni o contesti da completare"):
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


class ReplicationScaling(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_numbers_as_said_or_written(self):
        s = base(); item(s, "condizioni", "c2")["descrizione"] = "un tecnico formato ogni 3 distretti"
        self.assertRejected(s, "non compaiono nella citazione")
        s = base(); item(s, "contesti_target", "t2")["descrizione"] = "altri 5 distretti del consorzio dell'utente"
        self.assertRejected(s, "non compaiono nella citazione")

    def test_condition_slots(self):
        s = base(); c = item(s, "condizioni", "c3")
        c.update(status="PROPOSTA", note="casella proposta dalla skill, da compilare dall'utente", examined=False,
                 source_ref=None, data_fonte=None, testo_letto=None, riferimento_fonte=None, fonti_ids=[], documenti_ids=[],
                 descrizione=None)
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "requisito normativo da indicare")
        self.assertRejected(s, "solo se il registro non ha voci dichiarate o lette")  # Tema 6
        c["descrizione"] = "concessione di derivazione"
        self.assertRejected(s, "casella vuota")
        # Registro senza voci: una casella per ciascun tipo tranne `altro` (tutte o nessuna).
        s = base()
        for t in s["contesti_target"]:
            t["condizioni_ids"] = []
        tipi = vv.SLOT_TIPI
        s["condizioni"] = [{"id": f"c{k}", "tipo": tp, "descrizione": None, "testo_letto": None, "riferimento_fonte": None,
                            "fonti_ids": [], "documenti_ids": [], "status": "PROPOSTA",
                            "note": "casella proposta dalla skill, da compilare dall'utente", "examined": False,
                            "source_ref": None, "data_fonte": None, "fonti": []} for k, tp in enumerate(tipi, 1)]
        partial(s, "condizioni da indicare")
        self.assertValid(s)
        s["condizioni"].pop()
        self.assertRejected(s, "una per tipo (mancano: dipendenza)")
        s = base(); s["condizioni"] = []
        for t in s["contesti_target"]:
            t["condizioni_ids"] = []
        partial(s, "nessuna condizione indicata")
        self.assertRejected(s, "almeno una condizione")

    def test_targets_only_declared_or_read(self):
        s = base(); t = item(s, "contesti_target", "t2")
        t.update(status="PROPOSTA", note="contesto proposto dalla skill")
        self.assertRejected(s, "stato PROPOSTA non ammesso")
        s = base(); item(s, "contesti_target", "t1")["modalita"] = "esportazione"
        self.assertRejected(s, "modalita 'esportazione' non ammesso")
        s = base(); item(s, "contesti_target", "t1")["condizioni_ids"] = ["c9"]
        self.assertRejected(s, "condizioni_ids 'c9'")

    def test_no_targets_keeps_partial(self):
        s = base(); s["contesti_target"] = []
        self.assertRejected(s, "nessun contesto target")
        partial(s, "contesti target non indicati")
        s["questions"] = [{"id": "q1", "text": "In quali territori o organizzazioni volete replicare o trasferire il pilota?", "resolves": "contesti_target"}]
        self.assertValid(s)

    def test_no_forecast_or_scaling_potential(self):
        for text in ("alto potenziale di replicazione", "facilmente replicabile in tutta Europa", "la soluzione è scalabile",
                     "sarà adottato da altri consorzi", "diffusione prevista nei prossimi anni", "potenziale di mercato elevato",
                     "raggiungerà molti agricoltori", "la soluzione è solida"):
            s = base(); item(s, "contesti_target", "t1")["descrizione"] = text
            self.assertTrue(any("formula di conclusione" in e for e in vv.validate(s)), text)
        s = base(); item(s, "contesti_target", "t1")["potenziale_scala"] = "alto"
        self.assertRejected(s, "campo di conclusione")
        s = base(); item(s, "condizioni", "c1")["descrizione"] = "rete di distribuzione in pressione, condizione per la replicazione come scritta nel rapporto"
        self.assertValid(s)


if __name__ == "__main__":
    unittest.main()
