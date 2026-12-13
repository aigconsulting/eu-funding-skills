#!/usr/bin/env python3
"""Regole proprie di eu-funding-sustainability-planner: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_sustainability_planner.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_sustainability_planner as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-sustainability-planner.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-10"
REG = "misure"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano misure da compilare o da leggere nei testi"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def item(s, iid):
    return next(x for x in s[REG] if x["id"] == iid)


def unpasted(s):
    for f in s["fonti_da_consultare"]:
        f.update(status="PROPOSTA", examined=False, testo_incollato=False, source_ref=None, data_fonte=None,
                 riferimento_fonte=None, note="scaricato dal portale dall'utente e non incollato")
    return s


def missing():
    return {"value": None, "status": "MANCANTE", "note": None, "examined": False, "source_ref": None,
            "data_fonte": None, "fonti": []}


def slot(iid="x1", dimensione="istituzionale"):
    return {"id": iid, "dimensione": dimensione, "descrizione": None, "risultato_o_asset": None, "responsabile": None,
            "periodo": None, "fonte_di_finanziamento": None, "testo_letto": None, "riferimento_fonte": None,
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


class SustainabilityPlanner(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_proposta_slot_keeps_partial(self):
        s = base(); s[REG].append(slot())
        self.assertRejected(s, "COMPLETO incompatibile")
        self.assertValid(partial(s, "casella PROPOSTA da compilare"))
        s[REG][-1]["responsabile"] = "Comune"
        self.assertRejected(s, "casella vuota")

    def test_one_measure_per_dimension(self):
        s = partial(base()); s[REG] = [m for m in s[REG] if m["dimensione"] != "istituzionale"]; s["documenti"] = []
        self.assertRejected(s, "una misura per dimensione")
        s[REG].append(slot())
        self.assertValid(s)

    def test_only_opinion_request_blocks_without_slots(self):
        s = unpasted(base()); s[REG] = []; s["documenti"] = []
        s["progetto"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "manca il progetto: richiesta di soli pareri"
        s["refused"] = [{"request": "«il nostro progetto sarà sostenibile?»", "reason": "previsione di sostenibilità: fuori dal perimetro"}]
        s["questions"] = [{"id": "q1", "text": "Quale progetto deve coprire la scheda di sostenibilità?", "resolves": "progetto"}]
        self.assertValid(s)
        s[REG] = [slot()]
        self.assertRejected(s, "scheda bloccata")

    def test_future_funding_never_taken_for_granted(self):
        self.assertFormulaRejected(lambda t, x: item(t, "m1").__setitem__("fonte_di_finanziamento", x),
                                   ("fondi regionali già acquisiti", "finanziamento garantito dalla Regione", "risorse certe"))
        self.assertFormulaRejected(lambda t, x: item(t, "m1").__setitem__("note", x),
                                   ("la rete resterà operativa", "il progetto sarà sostenibile", "sostenibilità garantita",
                                    "il consorzio è economicamente sostenibile"))
        s = base(); item(s, "m1")["note"] = NOTE + ": «dopo M36 la manutenzione è garantita: la paghiamo con il bilancio ordinario, cioè con i contributi irrigui dei consorziati»"
        self.assertValid(s)

    def test_board_name_is_not_advice(self):
        s = base(); item(s, "m2")["responsabile"] = "consiglio di amministrazione del consorzio"
        self.assertValid(s)

    def test_numbers_only_as_said_or_read(self):
        s = base(); item(s, "m1")["periodo"] = "dopo M48"
        self.assertRejected(s, "mai a memoria")
        s = base(); item(s, "m3")["periodo"] = "M30-M36"
        self.assertRejected(s, "non compaiono nel testo letto")

    def test_conflict_between_proposal_and_resolution(self):
        s = base(); m = item(s, "m2")
        m.update(status="CONFLITTO_FONTI", note="la bozza e la delibera riportano responsabili diversi", examined=True,
                 source_ref="bozza, sezione 2.3, e delibera, dispositivo (esempio)", data_fonte=None, testo_letto=None,
                 riferimento_fonte=None, risultato_o_asset=None, responsabile=None, periodo=None, fonti_ids=["f2"],
                 fonti=[{"source_ref": "bozza, sezione 2.3", "examined": True, "data_fonte": "2026-11-30", "riportato": "ufficio tecnico"},
                        {"source_ref": "delibera, dispositivo", "examined": True, "data_fonte": "2026-11-25", "riportato": "consiglio di amministrazione"}])
        partial(s, "responsabile del monitoraggio in conflitto fra due testi")
        s["questions"] = [{"id": "q1", "text": "Quale dei due testi fa fede per il responsabile del monitoraggio?", "resolves": "m2"}]
        self.assertValid(s)
        m["responsabile"] = "ufficio tecnico"
        self.assertValid(s)  # Tema 3: un campo concorde resta compilato; va a null solo quello che diverge
        for k, v in list(m.items()):
            if v is None and k not in ("testo_letto", "riferimento_fonte", "data_fonte", "note", "source_ref"):
                m[k] = "come scritto nel testo"
        self.assertRejected(s, "va a null il campo di valore che diverge")

    def test_third_party_never_verified(self):
        s = base(); item(s, "m2")["note"] = "l'assessorato ci ha detto che i fondi ci sono"
        self.assertRejected(s, "dichiarazione di un terzo")

    def test_cited_commitment_letter_not_provided(self):
        s = partial(base(), "lettera di impegno citata e non fornita")
        s["documenti"].append({"id": "d2", "categoria": "lettera_di_impegno", "descrizione": "lettera di impegno del Comune",
                               "fornito": False, "status": "DICHIARATO", "note": NOTE, "examined": False, "source_ref": None,
                               "data_fonte": None, "fonti": []})
        s["questions"] = [{"id": "q1", "text": "Può fornire la lettera di impegno del Comune?", "resolves": "d2"}]
        self.assertValid(s)
        s["documenti"][-1]["status"] = "VERIFICATO"
        self.assertRejected(s, "citato e non fornito")


if __name__ == "__main__":
    unittest.main()
