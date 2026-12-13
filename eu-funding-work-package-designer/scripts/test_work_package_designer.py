#!/usr/bin/env python3
"""Regole proprie di eu-funding-work-package-designer: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_work_package_designer.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_work_package_designer as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-work-package-designer.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-10"
REG = "elementi"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano elementi da compilare o da leggere nei testi"):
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


def slot(iid="p1", tipo="deliverable", links=("e1",)):
    return {"id": iid, "tipo": tipo, "codice": None, "titolo": None, "wp": None, "partner": None, "periodo": None,
            "mesi_persona": None, "mezzo_di_verifica": None, "collegata_a": list(links), "testo_letto": None,
            "riferimento_fonte": None, "fonti_ids": [], "documenti_ids": [], "status": "PROPOSTA",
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


class WorkPackageDesigner(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_proposta_slot_keeps_partial(self):
        s = base(); s[REG].append(slot())
        self.assertRejected(s, "COMPLETO incompatibile")
        self.assertValid(partial(s, "casella PROPOSTA da compilare"))
        s[REG][-1]["codice"] = "D2.2"
        self.assertRejected(s, "casella vuota")

    def test_only_opinion_request_blocks_without_slots(self):
        s = unpasted(base()); s[REG] = []
        s["progetto"] = missing(); s["organizzazione"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "mancano progetto e organizzazione: richiesta generica"
        s["refused"] = [{"request": "«quanti work package servono?»", "reason": "work package aggiunti a memoria: fuori dal perimetro"}]
        s["questions"] = [{"id": "q1", "text": "Quale progetto deve coprire il piano di lavoro?", "resolves": "progetto"},
                          {"id": "q2", "text": "Per quale organizzazione si prepara il piano?", "resolves": "organizzazione"}]
        self.assertValid(s)
        s[REG] = [slot(links=())]
        self.assertRejected(s, "scheda bloccata")

    def test_code_without_title_and_wp_named(self):
        """Tema 11: basta il codice detto («MS3»), il titolo non si inventa; il wp non si ricava dalla numerazione."""
        s = base(); e = item(s, "e4"); e["titolo"] = None
        self.assertValid(s)
        e["codice"] = None
        self.assertRejected(s, "titolo o codice reale richiesto")
        s = base(); e = item(s, "e2")
        e["testo_letto"] = "T2.1 Detailed design of linings (M3-M8), led by Università di Valmora."
        self.assertRejected(s, "non si ricava dalla numerazione")
        e["wp"] = None
        self.assertValid(s)  # il collegamento al WP in collegata_a resta una forma proposta

    def test_declared_start_date_cited_in_project_note(self):
        s = base()
        s["progetto"]["note"] += "; l'utente dice anche: «il progetto parte a gennaio 2027»"
        self.assertValid(s)

    def test_project_months_never_converted_to_dates(self):
        s = base(); item(s, "e3")["periodo"] = "giugno 2029"
        self.assertRejected(s, "mai convertiti in date")
        s = base(); e = item(s, "e3"); e["periodo"] = "giugno 2029"
        e["note"] = NOTE + ": «nel WP2 mettiamo il deliverable D2.1, relazione sul collaudo dei canali, a giugno 2029»"
        self.assertValid(s)
        s = base(); item(s, "e1")["data_fine"] = "2029-06-30"
        self.assertRejected(s, "campo di conclusione")

    def test_person_months_only_as_said_or_read(self):
        s = base(); item(s, "e1")["mesi_persona"] = "60"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); item(s, "e3")["mesi_persona"] = "6"
        self.assertRejected(s, "mai a memoria")
        s = base(); item(s, "e1")["budget"] = "250000"
        self.assertRejected(s, "campo di conclusione")

    def test_no_critical_path_totals_or_judgements(self):
        self.assertFormulaRejected(lambda t, x: item(t, "e1").__setitem__("note", x),
                                   ("il WP2 è sul cammino critico", "in totale 48 mesi-persona", "durata stimata del WP2",
                                    "ritardo previsto per la milestone", "partner sovraccarico", "il piano di lavoro è solido"))

    def test_verification_means_only_for_milestones(self):
        s = base(); item(s, "e2")["mezzo_di_verifica"] = "verbale"
        self.assertRejected(s, "solo per una milestone")

    def test_links_exist(self):
        s = base(); item(s, "e3")["collegata_a"] = ["e9"]
        self.assertRejected(s, "non è l'id di una voce")

    def test_conflict_between_proposal_and_annex(self):
        s = base(); e = item(s, "e1")
        e.update(status="CONFLITTO_FONTI", note="proposta e descrizione dell'azione riportano periodi diversi", examined=True,
                 source_ref="proposta, sezione 3.1, e descrizione dell'azione, tabella dei work package (esempio)", data_fonte=None,
                 testo_letto=None, riferimento_fonte=None, periodo=None, mesi_persona=None, partner=None,
                 fonti=[{"source_ref": "proposta, sezione 3.1", "examined": True, "data_fonte": "2026-11-30", "riportato": "M3-M30"},
                        {"source_ref": "descrizione dell'azione, tabella dei work package", "examined": True, "data_fonte": "2027-03-15", "riportato": "M3-M33"}])
        partial(s, "periodo del WP2 in conflitto fra due testi")
        s["questions"] = [{"id": "q1", "text": "Quale dei due testi fa fede per il periodo del WP2?", "resolves": "e1"}]
        self.assertValid(s)
        e["periodo"] = "M3-M30"
        self.assertValid(s)  # Tema 3: un campo concorde resta compilato; va a null solo quello che diverge
        for k, v in list(e.items()):
            if v is None and k not in ("testo_letto", "riferimento_fonte", "data_fonte", "note", "source_ref"):
                e[k] = "come scritto nel testo"
        self.assertRejected(s, "va a null il campo di valore che diverge")

    def test_third_party_never_verified(self):
        s = base(); item(s, "e2")["note"] = "il Project Officer ci ha detto che va bene"
        self.assertRejected(s, "dichiarazione di un terzo")


if __name__ == "__main__":
    unittest.main()
