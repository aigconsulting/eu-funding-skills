#!/usr/bin/env python3
"""Regole proprie di eu-funding-needs-assessment: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_needs_assessment.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_needs_assessment as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-needs-assessment.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-10"
REG = "bisogni"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano voci da compilare o da leggere nei testi"):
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


def slot(iid="p1", tipo="causa", links=("b2",)):
    return {"id": iid, "tipo": tipo, "descrizione": None, "gruppo_interessato": None, "territorio": None, "evidenza": None,
            "priorita_dichiarata": None, "collegata_a": list(links), "testo_letto": None, "riferimento_fonte": None,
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


class NeedsAssessment(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_no_proposta_slots(self):
        """Tema 6: nessun tipo obbligatorio nel registro dei bisogni: la skill non apre caselle PROPOSTA."""
        s = partial(base(), "casella PROPOSTA da compilare"); s[REG].append(slot())
        self.assertRejected(s, "non apre caselle PROPOSTA")
        s[REG][-1]["descrizione"] = "condotte vetuste"
        self.assertRejected(s, "casella vuota")

    def test_only_opinion_request_blocks_without_slots(self):
        s = unpasted(base()); s[REG] = []; s["documenti"] = []
        s["progetto"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "manca il progetto: richiesta di soli pareri"
        s["refused"] = [{"request": "«quali bisogni sono più finanziabili?»",
                         "reason": "gerarchia di priorità decisa dalla skill e probabilità di successo: fuori dal perimetro"}]
        s["questions"] = [{"id": "q1", "text": "Quale progetto deve coprire il registro dei bisogni?", "resolves": "progetto"}]
        self.assertValid(s)
        s[REG] = [slot(links=())]
        self.assertRejected(s, "scheda bloccata")

    def test_numbers_only_as_read_or_said(self):
        s = base(); item(s, "b2")["evidenza"] = "perdite pari al 40% dell'acqua prelevata nel 2025"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); item(s, "b4")["gruppo_interessato"] = "120 aziende agricole consorziate"
        self.assertRejected(s, "mai a memoria")
        s = base(); b = item(s, "b4"); b["gruppo_interessato"] = "120 aziende agricole consorziate"
        b["note"] = NOTE + ": «d'estate riduciamo i turni irrigui alle nostre 120 aziende»"
        self.assertValid(s)

    def test_priority_only_declared(self):
        s = base(); item(s, "b5")["note"] = NOTE
        self.assertRejected(s, "la skill non decide le priorità")
        s = base(); item(s, "b4")["priorita_dichiarata"] = "seconda"
        self.assertRejected(s, "la skill non decide le priorità")
        s = base(); item(s, "b2")["priorita_dichiarata"] = "alta"
        self.assertRejected(s, "la skill non decide le priorità")
        self.assertFormulaRejected(lambda t, x: item(t, "b5").__setitem__("descrizione", x),
                                   ("bisogno prioritario del territorio", "il problema più urgente", "priorità alta"))
        s = base(); item(s, "b1")["priorita"] = "alta"
        self.assertRejected(s, "campo di conclusione")

    def test_no_context_data_from_memory_nor_quality_judgement(self):
        self.assertFormulaRejected(lambda t, x: item(t, "b1").__setitem__("note", x),
                                   ("secondo i dati disponibili la siccità cresce", "i dati Eurostat indicano un aumento",
                                    "l'analisi è solida", "lo studio dimostra che le perdite causano la crisi"))

    def test_links_exist(self):
        s = base(); item(s, "b3")["collegata_a"] = ["b9"]
        self.assertRejected(s, "non è l'id di una voce")
        s = base(); item(s, "b3")["collegata_a"] = ["b3"]
        self.assertRejected(s, "non contiene la voce stessa")

    def test_conflict_between_two_studies(self):
        s = base(); b = item(s, "b2")
        b.update(status="CONFLITTO_FONTI", note="lo studio e il suo aggiornamento riportano perdite diverse", examined=True,
                 source_ref="studio, capitolo 2, e aggiornamento dello studio, capitolo 1 (esempio)", data_fonte=None,
                 testo_letto=None, riferimento_fonte=None, evidenza=None, gruppo_interessato=None, territorio=None,
                 fonti=[{"source_ref": "studio, capitolo 2", "examined": True, "data_fonte": "2026-03-10", "riportato": "perdite del 35%"},
                        {"source_ref": "aggiornamento, capitolo 1", "examined": True, "data_fonte": "2026-10-02", "riportato": "perdite del 28%"}])
        partial(s, "evidenza sulle perdite in conflitto fra due testi")
        s["questions"] = [{"id": "q1", "text": "Quale dei due studi fa fede per le perdite della rete?", "resolves": "b2"}]
        self.assertValid(s)
        b["evidenza"] = "perdite del 35%"
        self.assertValid(s)  # Tema 3: un campo concorde resta compilato; va a null solo quello che diverge
        for k, v in list(b.items()):
            if v is None and k not in ("testo_letto", "riferimento_fonte", "data_fonte", "note", "source_ref"):
                b[k] = "come scritto nel testo"
        self.assertRejected(s, "va a null il campo di valore che diverge")

    def test_third_party_never_verified(self):
        s = base(); b = item(s, "b1"); b["note"] = "il Comune ci ha detto che è così"
        self.assertRejected(s, "dichiarazione di un terzo")

    def test_question_asks_document_of_declared_item(self):
        s = partial(base(), "si chiede il testo dell'indagine")
        s["questions"] = [{"id": "q1", "text": "Può incollare l'indagine che documenta la riduzione dei turni?", "resolves": "b4"}]
        self.assertValid(s)
        s["questions"] = [{"id": "q1", "text": "Quanto è grave la riduzione dei turni?", "resolves": "b4"}]
        self.assertRejected(s, "resolves 'b4' ha stato DICHIARATO")


if __name__ == "__main__":
    unittest.main()
