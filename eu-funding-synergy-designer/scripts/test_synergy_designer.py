#!/usr/bin/env python3
"""Regole proprie di eu-funding-synergy-designer: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_synergy_designer.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_synergy_designer as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-synergy-designer.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2027-06-10"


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


class SynergyDesigner(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_rules_only_read(self):
        s = base(); declared(item(s, "regole", "r1"))
        self.assertRejected(s, "stato DICHIARATO non ammesso")

    def test_declared_financing_open_and_document_request(self):
        s = base(); declared(item(s, "finanziamenti", "fin2")); s["aritmetica"] = []
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "contributo regionale riferito dall'utente")
        s["questions"] = [{"id": "q1", "text": "Può incollare il decreto di concessione del contributo regionale?", "resolves": "fin2"}]
        self.assertValid(s)

    def test_period_and_amount_as_written(self):
        s = base(); item(s, "finanziamenti", "fin2")["periodo"] = "dal 2026-10-01 al 2029-09-30"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); item(s, "voci_di_costo", "v1")["numero"] = 320000
        self.assertRejected(s, "non compare nel valore scritto")
        s = base(); item(s, "voci_di_costo", "v1")["unita"] = "dollari"
        self.assertRejected(s, "unita 'dollari' non ammessa")

    def test_cost_links_to_financing(self):
        s = base(); item(s, "voci_di_costo", "v1")["finanziamenti_ids"] = ["fin9"]
        self.assertRejected(s, "finanziamenti_ids 'fin9'")
        s = base(); item(s, "voci_di_costo", "v1")["id"] = "fin1"
        self.assertRejected(s, "id ripetuti fra finanziamenti e voci di costo")

    def test_conflict_nulls_values(self):
        s = base(); f = item(s, "finanziamenti", "fin2"); s["aritmetica"] = []
        f.update(status="CONFLITTO_FONTI", note="decreto e rettifica divergono sull'importo", data_fonte=None,
                 source_ref="decreto, punto 2 del dispositivo; rettifica, punto 1", fonti=[
                     {"source_ref": "decreto, punto 2 del dispositivo", "examined": True, "data_fonte": "2026-10-05", "riportato": "EUR 450.000"},
                     {"source_ref": "rettifica, punto 1", "examined": True, "data_fonte": "2027-03-03", "riportato": "EUR 430.000"}])
        partial(s, "contributo regionale in conflitto")
        s["questions"] = [{"id": "q1", "text": "Quale testo fa fede sull'importo del contributo regionale?", "resolves": "fin2"}]
        self.assertRejected(s, "va a null il campo di valore che diverge")
        f.update(periodo=None, importo=None, numero=None, unita=None, testo_letto=None)
        self.assertValid(s)

    def test_arithmetic_on_indicated_values_same_register(self):
        s = base(); s["aritmetica"][0]["descrizione"] = "somma dei contributi"
        self.assertRejected(s, "aritmetica sui valori indicati")
        s = base(); s["aritmetica"][0].update(operandi=["fin1", "v1"], risultato=1510000)
        self.assertRejected(s, "stesso _registro")
        s = base(); s["aritmetica"][0]["operandi"] = ["fin1", "r1"]
        self.assertRejected(s, "nessuna costante")
        s = base(); s["aritmetica"][0]["risultato"] = 1600000
        self.assertRejected(s, "diverso dall'aritmetica")
        s = base(); s["aritmetica"][0].update(operandi=["v1", "v2"], risultato=830000)
        self.assertValid(s)

    def test_no_arithmetic_in_blocked_sheet(self):
        s = unpasted(base(), keep_na=False); s["regole"] = []
        s["progetto"] = {"value": None, "status": "DA_CONFERMARE", "note": "l'utente nomina due progetti senza dire quale (messaggio del 2027-04-02)", "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}  # con voci dichiarate il progetto non è MANCANTE (Tema 2)
        for coll in ("finanziamenti", "voci_di_costo"):
            for v in s[coll]:
                declared(v)
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "progetto da confermare fra i due nominati"
        s["questions"] = [{"id": "q1", "text": "Quale progetto deve coprire il registro?", "resolves": "progetto"}]
        self.assertRejected(s, "nessuna operazione in una scheda bloccata")
        s["aritmetica"] = []
        self.assertValid(s)

    def test_no_conclusions_on_double_funding(self):
        def set_descr(t, text): item(t, "voci_di_costo", "v2")["descrizione"] = text
        self.assertFormulaRejected(base(), set_descr, (
            "nessun doppio finanziamento fra LIFE e FESR", "non c'è doppio finanziamento", "doppio finanziamento escluso",
            "nessuna sovrapposizione fra le voci", "il cumulo è consentito", "cumulo vietato",
            "combinazione consigliata fra LIFE e FESR", "potete combinare i due contributi",
            "potete cumulare i contributi", "il lotto B è complementare", "le voci sono compatibili",
            "costo finanziato due volte", "il costo è ammissibile", "la regola si interpreta come divieto"))
        s = base(); item(s, "voci_di_costo", "v2")["rischio_sovrapposizione"] = "basso"
        self.assertRejected(s, "campo di conclusione")
        s = base(); item(s, "regole", "r2")["descrizione"] = "regola del decreto sul cumulo con altri finanziamenti pubblici per le stesse spese, come scritta"
        self.assertValid(s)

    def test_ga_read_needs_rules(self):
        s = base(); s["regole"] = []
        self.assertRejected(s, "almeno una regola letta")

    def test_no_financing_keeps_partial(self):
        s = base(); s["finanziamenti"] = []; s["aritmetica"] = []
        for v in s["voci_di_costo"]:
            v["finanziamenti_ids"] = []
        self.assertRejected(s, "nessun finanziamento o progetto registrato")
        partial(s, "nessun finanziamento registrato")
        s["questions"] = [{"id": "q1", "text": "Quali altri finanziamenti riguardano il progetto?", "resolves": "finanziamenti"}]
        self.assertValid(s)

    def test_not_applicable_source_needs_user_declaration(self):
        s = base(); item(s, "fonti_da_consultare", "f3")["note"] = "linee guida generiche"
        self.assertRejected(s, "NON_APPLICABILE solo per un'assenza dichiarata")

    def test_no_text_asks_for_it(self):
        s = unpasted(base()); s["regole"] = []; s["aritmetica"] = []; s["voci_di_costo"] = []
        s["finanziamenti"] = [declared(item(base(), "finanziamenti", "fin2"))]
        partial(s, "nessun testo incollato")
        s["questions"] = [{"id": "q1", "text": "Può incollare il testo del Grant Agreement sul finanziamento da più fonti?", "resolves": "f1"}]
        self.assertValid(s)
        s["questions"] = []
        self.assertRejected(s, "una domanda che ne chieda il testo")


if __name__ == "__main__":
    unittest.main()
