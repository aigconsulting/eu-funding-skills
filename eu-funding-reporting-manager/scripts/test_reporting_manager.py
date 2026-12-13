#!/usr/bin/env python3
"""Regole proprie di eu-funding-reporting-manager: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_reporting_manager.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_reporting_manager as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-reporting-manager.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2027-04-02"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano voci da leggere nei testi"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def item(s, coll, iid):
    return next(x for x in s[coll] if x["id"] == iid)


def declared(it, **kw):
    it.update(status="DICHIARATO", note=NOTE, examined=False, source_ref=None, data_fonte=None, testo_letto=None,
              riferimento_fonte=None, fonti_ids=[], documenti_ids=[], **kw)
    return it


def unpasted(s, keep_na=True):
    """Tutte le fonti come PROPOSTA (scaricate o citate, non incollate)."""
    for f in s["fonti_da_consultare"]:
        if keep_na and f["status"] == "NON_APPLICABILE":
            continue
        f.update(status="PROPOSTA", examined=False, testo_incollato=False, source_ref=None, data_fonte=None,
                 riferimento_fonte=None, note="scaricato dal portale dall'utente e non incollato")
    return s


def fact_declared(value):
    return {"value": value, "status": "DICHIARATO", "note": NOTE, "examined": False, "source_ref": None,
            "data_fonte": None, "fonti": []}


def missing():
    return {"value": None, "status": "MANCANTE", "note": None, "examined": False, "source_ref": None,
            "data_fonte": None, "fonti": []}


class Base(unittest.TestCase):
    def errs(self, s):
        return vv.validate(s)

    def assertRejected(self, s, fragment):
        e = self.errs(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(self.errs(s), [])

    def assertFormulaRejected(self, s, path_setter, texts):
        for text in texts:
            t = copy.deepcopy(s); path_setter(t, text)
            self.assertRejected(t, "formula di conclusione")


def cost_declared(cid="k9", importo="20.000 euro", numero=20000, fase="sostenuto_dichiarato"):
    return {"id": cid, "periodo_id": "p1", "categoria_di_costo": "viaggi", "descrizione": "missioni del primo periodo, come dichiarate",
            "fase": fase, "importo": importo, "numero": numero, "unita": "euro" if importo else None, "testo_letto": None,
            "riferimento_fonte": None, "fonti_ids": [], "documenti_ids": [], "status": "DICHIARATO",
            "note": "dichiarato nel messaggio dell'utente del 2028-10-03: «20.000 euro di missioni»", "examined": False,
            "source_ref": None, "data_fonte": None, "fonti": []}


class ReportingManager(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_missing_essentials_block_data(self):
        s = unpasted(base()); s["periodi"] = []; s["contenuti_richiesti"] = []; s["aritmetica"] = []
        s["costi"] = [c for c in s["costi"] if c["status"] == "DICHIARATO"]
        for c in s["costi"]:
            c["periodo_id"] = None
        s["beneficiario"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "manca l'organizzazione beneficiaria"
        s["questions"] = [{"id": "q1", "text": "Per quale beneficiario deve preparare il registro la scheda?", "resolves": "beneficiario"}]
        self.assertValid(s)
        s["aritmetica"] = copy.deepcopy(base()["aritmetica"])
        self.assertRejected(s, "nessuna operazione in una scheda bloccata")

    def test_contents_only_read_never_declared(self):
        s = base(); declared(item(s, "contenuti_richiesti", "c1"))
        self.assertRejected(s, "stato DICHIARATO non ammesso")

    def test_cost_without_amount_is_missing(self):
        s = base(); s["costi"].append(cost_declared(importo=None, numero=None))
        self.assertRejected(s, "costo dichiarato senza importo")
        s = base(); c = cost_declared(importo=None, numero=None)
        c.update(status="MANCANTE", note="dichiarato nel messaggio dell'utente del 2028-10-03 senza importo: «abbiamo avuto anche delle missioni»")
        s["costi"].append(c); partial(s, "importo delle missioni non dichiarato")
        self.assertValid(s)

    def test_number_as_written(self):
        s = base(); item(s, "costi", "k2")["numero"] = 185000
        self.assertRejected(s, "non compare nel valore scritto")

    def test_accepted_only_from_agency_letter(self):
        s = base(); item(s, "costi", "k3")["fase"] = "accettato_dall_agenzia"
        self.assertRejected(s, "la skill non accetta costi")

    def test_budget_phase_only_read(self):
        s = base(); s["costi"].append(cost_declared(fase="budget_letto_negli_allegati")); partial(s)
        self.assertRejected(s, "budget_letto_negli_allegati solo per un importo letto")

    def test_arithmetic_only_declared_values_shown_as_such(self):
        s = base(); s["aritmetica"][0]["risultato"] = 230000
        self.assertRejected(s, "diverso dall'aritmetica")
        s = base(); s["aritmetica"][0]["descrizione"] = "totale dei costi del primo periodo"
        self.assertRejected(s, "aritmetica sui valori indicati")
        s = base(); s["aritmetica"][0]["operandi"] = ["k1", "k2"]
        self.assertRejected(s, "stesso fase")

    def test_no_eligibility_or_rates_from_memory(self):
        def set_note(t, text): item(t, "costi", "k2")["descrizione"] = text
        self.assertFormulaRejected(base(), set_note, (
            "i costi di personale sono ammissibili", "costi che saranno accettati dall'agenzia",
            "costi indiretti al 25% dei costi diretti", "il saldo previsto è positivo", "il pagamento arriverà a breve",
            "tasso di errore stimato"))
        s = base(); item(s, "contenuti_richiesti", "c2")["descrizione"] = "rendiconto delle categorie di costi ammissibili"
        self.assertValid(s)
        s = base(); item(s, "costi", "k2")["tasso_forfettario"] = "25%"
        self.assertRejected(s, "campo di conclusione")

    def test_period_and_deadline_as_written(self):
        s = base(); item(s, "periodi", "p1")["termine"] = "entro il 31 dicembre 2028"
        self.assertRejected(s, "mai una data o un termine calcolato")

    def test_declared_period_open_with_text_request(self):
        s = base(); declared(item(s, "periodi", "p1"), periodo="primi 18 mesi", termine=None)
        partial(s, "periodo riferito dall'utente")
        s["questions"] = [{"id": "q1", "text": "Può incollare il testo del Grant Agreement sui periodi di reporting?", "resolves": "p1"}]
        self.assertValid(s)

    def test_conflict_between_ga_and_guide(self):
        s = base(); p = item(s, "periodi", "p1")
        p.update(status="CONFLITTO_FONTI", note="Grant Agreement e guida riportano termini diversi", examined=True,
                 source_ref="Grant Agreement, articolo 21, e guida, sezione 6.1 (esempio)", data_fonte=None, testo_letto=None,
                 riferimento_fonte=None, periodo=None, termine=None, fonti_ids=["f1", "f4"],
                 fonti=[{"source_ref": "Grant Agreement, articolo 21", "examined": True, "data_fonte": "2027-03-15", "riportato": "entro 60 giorni"},
                        {"source_ref": "guida, sezione 6.1", "examined": True, "data_fonte": "2027-01-20", "riportato": "entro 90 giorni"}])
        partial(s, "termine della relazione in conflitto")
        s["questions"] = [{"id": "q1", "text": "Quale dei due testi fa fede per il termine della relazione?", "resolves": "p1"}]
        self.assertValid(s)
        p["termine"] = "entro 60 giorni"
        self.assertValid(s)  # Tema 3: un campo concorde resta compilato; va a null solo quello che diverge
        for k, v in list(p.items()):
            if v is None and k not in ("testo_letto", "riferimento_fonte", "data_fonte", "note", "source_ref"):
                p[k] = "come scritto nel testo"
        self.assertRejected(s, "va a null il campo di valore che diverge")


if __name__ == "__main__":
    unittest.main()
