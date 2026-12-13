#!/usr/bin/env python3
"""Regole proprie di eu-funding-impact-assessment: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_impact_assessment.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_impact_assessment as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-impact-assessment.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-10"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano percorsi da compilare o da leggere nei testi"):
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


def slot(iid="x1", dimensione="sociale", attesi=()):
    return {"id": iid, "dimensione": dimensione, "descrizione": None, "risultato": None, "destinatari": None,
            "attesi_ids": list(attesi), "testo_letto": None, "riferimento_fonte": None, "fonti_ids": [],
            "documenti_ids": [], "status": "PROPOSTA", "note": "casella proposta dalla skill, da compilare o confermare dall'utente",
            "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}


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


class ImpactAssessment(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_proposta_slot_keeps_partial(self):
        s = base(); s["percorsi"].append(slot(attesi=("o2",)))
        self.assertRejected(s, "COMPLETO incompatibile")
        self.assertValid(partial(s, "casella PROPOSTA da compilare"))
        s["percorsi"][-1]["destinatari"] = "comuni del comprensorio"
        self.assertRejected(s, "casella vuota")

    def test_one_pathway_per_dimension(self):
        s = partial(base()); s["percorsi"] = [p for p in s["percorsi"] if p["dimensione"] != "sociale"]
        self.assertRejected(s, "un percorso per dimensione")
        s["percorsi"].append(slot())
        self.assertValid(s)

    def test_expected_outcomes_only_read_in_call(self):
        s = partial(base()); a = get(s, "attesi_call", "o1")
        a.update(status="DICHIARATO", note=NOTE, examined=False, source_ref=None, data_fonte=None, testo_letto=None,
                 riferimento_fonte=None, fonti_ids=[])
        self.assertRejected(s, "stato DICHIARATO non ammesso")
        s = base(); a = get(s, "attesi_call", "o1"); a["fonti_ids"] = ["f2"]
        a["source_ref"] = "bozza della parte B della proposta incollata dall'utente, versione del 2026-11-30 (esempio), sezione 2.1"
        a["data_fonte"] = "2026-11-30"
        self.assertRejected(s, "mai a memoria")

    def test_only_opinion_request_blocks_without_slots(self):
        s = unpasted(base()); s["percorsi"] = []; s["attesi_call"] = []
        s["progetto"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "manca il progetto: richiesta di soli pareri"
        s["refused"] = [{"request": "«il nostro impatto è abbastanza alto?»", "reason": "stima quantitativa dell'impatto e giudizio sull'eccellenza: fuori dal perimetro"}]
        s["questions"] = [{"id": "q1", "text": "Quale progetto deve coprire la scheda dell'impatto?", "resolves": "progetto"}]
        self.assertValid(s)
        s["percorsi"] = [slot()]
        self.assertRejected(s, "scheda bloccata")

    def test_no_estimates_or_quality_judgements(self):
        self.assertFormulaRejected(lambda t, x: get(t, "percorsi", "p2").__setitem__("note", x),
                                   ("impatto significativo sui consorzi", "la proposta è molto ambiziosa", "progetto eccellente",
                                    "il rivestimento genererà nuovi posti di lavoro", "il valore dell'impatto è stimato in"))
        s = base(); get(s, "percorsi", "p2")["beneficio_stimato"] = "alto"
        self.assertRejected(s, "campo di conclusione")

    def test_numbers_only_as_read_or_said(self):
        s = base(); get(s, "percorsi", "p3")["destinatari"] = "350 aziende agricole consorziate"
        self.assertRejected(s, "mai a memoria")
        s = base(); get(s, "percorsi", "p2")["destinatari"] = "altri 5 consorzi irrigui della regione"
        self.assertRejected(s, "non compaiono nel testo letto")

    def test_links_to_expected(self):
        s = base(); get(s, "percorsi", "p2")["attesi_ids"] = ["o9"]
        self.assertRejected(s, "non è l'id di una voce")

    def test_conflict_between_two_texts(self):
        s = base(); p = get(s, "percorsi", "p2")
        p.update(status="CONFLITTO_FONTI", note="la bozza e il piano di sfruttamento riportano destinatari diversi", examined=True,
                 source_ref="bozza, sezione 2.1, e piano di sfruttamento, capitolo 1 (esempio)", data_fonte=None,
                 testo_letto=None, riferimento_fonte=None, risultato=None, destinatari=None,
                 fonti=[{"source_ref": "bozza, sezione 2.1", "examined": True, "data_fonte": "2026-11-30", "riportato": "altri consorzi della regione"},
                        {"source_ref": "piano di sfruttamento, capitolo 1", "examined": True, "data_fonte": "2026-12-04", "riportato": "imprese di costruzione idraulica"}])
        partial(s, "destinatari del percorso economico in conflitto fra due testi")
        s["questions"] = [{"id": "q1", "text": "Quale dei due testi fa fede per i destinatari del percorso economico?", "resolves": "p2"}]
        self.assertValid(s)
        p["destinatari"] = "altri consorzi"
        self.assertValid(s)  # Tema 3: un campo concorde resta compilato; va a null solo quello che diverge
        for k, v in list(p.items()):
            if v is None and k not in ("testo_letto", "riferimento_fonte", "data_fonte", "note", "source_ref"):
                p[k] = "come scritto nel testo"
        self.assertRejected(s, "va a null il campo di valore che diverge")

    def test_third_party_never_verified(self):
        s = base(); get(s, "percorsi", "p2")["note"] = "il consulente ci ha detto che è così"
        self.assertRejected(s, "dichiarazione di un terzo")


if __name__ == "__main__":
    unittest.main()
