#!/usr/bin/env python3
"""Regole proprie di eu-funding-stakeholder-analysis: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_stakeholder_analysis.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_stakeholder_analysis as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-stakeholder-analysis.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-10"
REG = "portatori"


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


def slot(iid="p1", categoria="imprese"):
    return {"id": iid, "categoria": categoria, "soggetto": None, "ruolo": None, "interesse": None,
            "coinvolgimento_previsto": None, "periodo": None, "influenza_dichiarata": None, "testo_letto": None,
            "riferimento_fonte": None, "fonti_ids": [], "documenti_ids": [], "status": "PROPOSTA",
            "note": "casella proposta dalla skill, da compilare o confermare dall'utente", "examined": False,
            "source_ref": None, "data_fonte": None, "fonti": []}


class Base(unittest.TestCase):
    def assertRejected(self, s, fragment):
        e = vv.validate(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(vv.validate(s), [])

    def assertFormulaRejected(self, setter, texts, fragment="formula di conclusione"):
        for text in texts:
            t = base(); setter(t, text)
            self.assertRejected(t, fragment)


class StakeholderAnalysis(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_no_proposta_slots(self):
        """Tema 6: nessuna categoria obbligatoria nel registro dei portatori: la skill non apre caselle PROPOSTA."""
        s = partial(base(), "casella PROPOSTA da compilare"); s[REG].append(slot())
        self.assertRejected(s, "non apre caselle PROPOSTA")
        s[REG][-1]["soggetto"] = "camera di commercio locale"
        self.assertRejected(s, "casella vuota")

    def test_only_opinion_request_blocks_without_slots(self):
        s = unpasted(base()); s[REG] = []; s["documenti"] = []
        s["progetto"] = missing(); s["organizzazione"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "mancano progetto e organizzazione: richiesta di soli pareri"
        s["refused"] = [{"request": "«chi conviene coinvolgere?»", "reason": "classe o priorità dei portatori di interesse: fuori dal perimetro"}]
        s["questions"] = [{"id": "q1", "text": "Quale progetto deve coprire il registro dei portatori di interesse?", "resolves": "progetto"},
                          {"id": "q2", "text": "Per quale organizzazione si tiene il registro?", "resolves": "organizzazione"}]
        self.assertValid(s)
        s[REG] = [slot()]
        self.assertRejected(s, "scheda bloccata")

    def test_influence_only_declared(self):
        s = base(); item(s, "s2")["note"] = NOTE
        self.assertRejected(s, "la skill non valuta influenza o potere")
        s = base(); item(s, "s1")["influenza_dichiarata"] = "media"
        self.assertRejected(s, "la skill non valuta influenza o potere")
        s = base(); item(s, "s4")["influenza_dichiarata"] = "media"
        self.assertRejected(s, "la skill non valuta influenza o potere")
        self.assertFormulaRejected(lambda t, x: item(t, "s3").__setitem__("ruolo", x),
                                   ("autorità con influenza alta", "stakeholder chiave per il progetto", "potere elevato sulle concessioni"))
        s = base(); item(s, "s1")["potere"] = "alto"
        self.assertRejected(s, "campo di conclusione")

    def test_no_adhesion_taken_for_granted(self):
        self.assertFormulaRejected(lambda t, x: item(t, "s4").__setitem__("coinvolgimento_previsto", x),
                                   ("l'associazione ha aderito al progetto", "adesione acquisita"))
        s = base(); item(s, "s4")["note"] = NOTE + ": «l'associazione ha aderito; consultazione pubblica verso M6, a loro interessano le tariffe»"
        self.assertValid(s)

    def test_no_person_names(self):
        s = base(); item(s, "s3")["soggetto"] = "dott. Bianchi della Regione"
        self.assertRejected(s, "persona nominata")
        s = base(); item(s, "s3")["soggetto"] = "dirigente dell'ufficio risorse idriche della Regione"
        self.assertValid(s)

    def test_numbers_and_period_as_said(self):
        s = base(); item(s, "s4")["periodo"] = "M9"
        self.assertRejected(s, "mai a memoria")
        s = base(); item(s, "s2")["coinvolgimento_previsto"] = "incontri di presentazione nei 4 distretti irrigui"
        self.assertRejected(s, "mai a memoria")

    def test_conflict_between_proposal_and_minutes(self):
        s = base(); r = item(s, "s3")
        r.update(status="CONFLITTO_FONTI", note="la lettera e il verbale riportano ruoli diversi", examined=True,
                 source_ref="lettera di sostegno, secondo paragrafo, e verbale dell'incontro, punto 2 (esempio)", data_fonte=None,
                 testo_letto=None, riferimento_fonte=None, ruolo=None, coinvolgimento_previsto=None, documenti_ids=["d1"],
                 fonti=[{"source_ref": "lettera di sostegno, secondo paragrafo", "examined": True, "data_fonte": "2026-11-20", "riportato": "comitato consultivo"},
                        {"source_ref": "verbale dell'incontro, punto 2", "examined": True, "data_fonte": "2026-12-05", "riportato": "partner associato"}])
        partial(s, "ruolo della Regione in conflitto fra due testi")
        s["questions"] = [{"id": "q1", "text": "Quale dei due testi fa fede per il ruolo della Regione?", "resolves": "s3"}]
        self.assertValid(s)
        r["ruolo"] = "partner associato"
        self.assertValid(s)  # Tema 3: un campo concorde resta compilato; va a null solo quello che diverge
        for k, v in list(r.items()):
            if v is None and k not in ("testo_letto", "riferimento_fonte", "data_fonte", "note", "source_ref"):
                r[k] = "come scritto nel testo"
        self.assertRejected(s, "va a null il campo di valore che diverge")

    def test_third_party_never_verified(self):
        s = base(); item(s, "s3")["note"] = "l'assessore ci ha detto che la Regione ci sostiene"
        self.assertRejected(s, "dichiarazione di un terzo")

    def test_cited_letter_not_provided(self):
        s = partial(base(), "lettera di sostegno citata e non fornita")
        s["documenti"].append({"id": "d2", "categoria": "lettera_di_sostegno", "descrizione": "lettera del distretto agricolo",
                               "fornito": False, "status": "DICHIARATO", "note": NOTE, "examined": False, "source_ref": None,
                               "data_fonte": None, "fonti": []})
        s["questions"] = [{"id": "q1", "text": "Può fornire la lettera del distretto agricolo?", "resolves": "d2"}]
        self.assertValid(s)
        s["documenti"][-1].update(status="VERIFICATO")
        self.assertRejected(s, "citato e non fornito")


if __name__ == "__main__":
    unittest.main()
