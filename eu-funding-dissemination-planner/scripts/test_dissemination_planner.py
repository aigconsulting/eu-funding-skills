#!/usr/bin/env python3
"""Regole proprie di eu-funding-dissemination-planner: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_dissemination_planner.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_dissemination_planner as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-dissemination-planner.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-10"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano azioni da compilare o da leggere nei testi"):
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


def slot(iid="x1", tipo="sfruttamento"):
    return {"id": iid, "tipo": tipo, "descrizione": None, "pubblico": None, "canale": None, "periodo": None,
            "responsabile": None, "indicatore_dichiarato": None, "testo_letto": None, "riferimento_fonte": None,
            "fonti_ids": [], "documenti_ids": [], "status": "PROPOSTA",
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


class DisseminationPlanner(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_proposta_slot_only_for_uncovered_type(self):
        """Tema 6: casella PROPOSTA solo per un tipo senza voci, una per tipo, mai per un tipo coperto."""
        s = partial(base(), "casella PROPOSTA da compilare"); s["azioni"].append(slot())
        self.assertRejected(s, "nessuna casella PROPOSTA per un tipo coperto")
        s = partial(base(), "casella PROPOSTA da compilare")
        s["azioni"] = [a for a in s["azioni"] if a["tipo"] != "sfruttamento"] + [slot()]
        self.assertValid(s)
        s["azioni"][-1]["canale"] = "newsletter"
        self.assertRejected(s, "casella vuota")
        s["azioni"][-1]["canale"] = None
        s["azioni"].append(dict(slot(), id="a98"))
        self.assertRejected(s, "una sola casella PROPOSTA per il tipo 'sfruttamento'")

    def test_one_action_per_type(self):
        s = partial(base()); s["azioni"] = [a for a in s["azioni"] if a["tipo"] != "sfruttamento"]
        self.assertRejected(s, "un'azione per tipo")
        s["azioni"].append(slot())
        self.assertValid(s)

    def test_obligations_only_read_in_ga_or_call(self):
        s = partial(base()); o = get(s, "obblighi", "v1")
        o.update(status="DICHIARATO", note=NOTE, examined=False, source_ref=None, data_fonte=None, testo_letto=None,
                 riferimento_fonte=None, fonti_ids=[])
        self.assertRejected(s, "stato DICHIARATO non ammesso")
        s = base(); o = get(s, "obblighi", "v1"); o["fonti_ids"] = ["f3"]
        self.assertRejected(s, "si leggono nel Grant Agreement o nella call")

    def test_kpi_only_as_said_or_read(self):
        s = base(); get(s, "azioni", "a1")["indicatore_dichiarato"] = "1000 visite all'anno"
        self.assertRejected(s, "mai a memoria")
        s = base(); get(s, "azioni", "a2")["indicatore_dichiarato"] = "500 download"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); get(s, "azioni", "a1")["kpi"] = "1000"
        self.assertRejected(s, "campo di conclusione")

    def test_no_promised_visibility_or_compliance(self):
        self.assertFormulaRejected(lambda t, x: get(t, "azioni", "a1").__setitem__("note", x),
                                   ("la pagina raggiungerà tutti i cittadini", "ampia visibilità del progetto",
                                    "visibilità garantita dal sito", "obblighi di visibilità rispettati",
                                    "il piano è conforme all'open access"))

    def test_only_opinion_request_blocks_without_slots(self):
        s = unpasted(base()); s["azioni"] = []; s["obblighi"] = []
        s["progetto"] = missing(); s["organizzazione"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "mancano progetto e organizzazione: richiesta generica"
        s["refused"] = [{"request": "«quanta visibilità serve?»", "reason": "obblighi di visibilità scritti a memoria: fuori dal perimetro"}]
        s["questions"] = [{"id": "q1", "text": "Quale progetto deve coprire il piano di disseminazione?", "resolves": "progetto"},
                          {"id": "q2", "text": "Per quale organizzazione si prepara il piano?", "resolves": "organizzazione"}]
        self.assertValid(s)
        s["azioni"] = [slot()]
        self.assertRejected(s, "scheda bloccata")

    def test_ga_downloaded_not_pasted_stays_proposta(self):
        s = partial(base(), "modello di Grant Agreement scaricato e non incollato"); s["obblighi"] = []
        g = get(s, "fonti_da_consultare", "f2")
        g.update(status="VERIFICATO", testo_incollato=False, note="scaricato dal portale dall'utente")
        self.assertRejected(s, "fonte senza testo incollato")
        g.update(status="PROPOSTA", examined=False, source_ref=None, data_fonte=None, riferimento_fonte=None)
        s["questions"] = [{"id": "q1", "text": "Può incollare il testo del modello di Grant Agreement?", "resolves": "f2"}]
        self.assertValid(s)

    def test_conflict_between_two_texts(self):
        s = base(); a = get(s, "azioni", "a2")
        a.update(status="CONFLITTO_FONTI", note="la bozza e il piano interno riportano canali diversi", examined=True,
                 source_ref="bozza, sezione 2.2, e piano di comunicazione interno, punto 3 (esempio)", data_fonte=None,
                 testo_letto=None, riferimento_fonte=None, pubblico=None, canale=None, periodo=None, responsabile=None,
                 fonti=[{"source_ref": "bozza, sezione 2.2", "examined": True, "data_fonte": "2026-11-30", "riportato": "rivista ad accesso aperto"},
                        {"source_ref": "piano interno, punto 3", "examined": True, "data_fonte": "2026-12-06", "riportato": "atti di convegno"}])
        partial(s, "canale dell'articolo in conflitto fra due testi")
        s["questions"] = [{"id": "q1", "text": "Quale dei due testi fa fede per il canale dell'articolo?", "resolves": "a2"}]
        self.assertValid(s)
        a["canale"] = "rivista"
        self.assertValid(s)  # Tema 3: un campo concorde resta compilato; va a null solo quello che diverge
        for k, v in list(a.items()):
            if v is None and k not in ("testo_letto", "riferimento_fonte", "data_fonte", "note", "source_ref"):
                a[k] = "come scritto nel testo"
        self.assertRejected(s, "va a null il campo di valore che diverge")

    def test_third_party_never_verified(self):
        s = base(); get(s, "azioni", "a2")["note"] = "il Project Officer ci ha detto che basta così"
        self.assertRejected(s, "dichiarazione di un terzo")


if __name__ == "__main__":
    unittest.main()
