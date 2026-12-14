import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_financial_checker as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-financial-checker.json").read_text(encoding="utf-8"))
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
              riferimento_fonte=None, fonti_ids=[], documenti_ids=[], fonti=[])
    it.update(kw)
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


def conflict(it, ref_a, date_a, said_a, ref_b, date_b, said_b, nulls=()):
    """Forma unica di una voce in CONFLITTO_FONTI."""
    it.update(status="CONFLITTO_FONTI", note="i due testi incollati riportano cose diverse", examined=True,
              source_ref=f"{ref_a}; {ref_b}", data_fonte=None, testo_letto=None,
              fonti=[{"source_ref": ref_a, "examined": True, "data_fonte": date_a, "riportato": said_a},
                     {"source_ref": ref_b, "examined": True, "data_fonte": date_b, "riportato": said_b}])
    for f in nulls:
        it[f] = None
    return it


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

import show_arithmetic as sa  # noqa: E402


def par(s, iid="p1"):
    return item(s, "parametri", iid)


def voce(s, iid="v1"):
    return item(s, "voci", iid)


def ari(s, iid):
    return item(s, "aritmetica", iid)


def slot(iid, tipo="tasso_di_finanziamento"):
    return {"id": iid, "tipo": tipo, "valore": None, "numero": None, "unita": None, "testo_letto": None,
            "riferimento_fonte": None, "fonti_ids": [], "documenti_ids": [], "status": "PROPOSTA",
            "note": "casella proposta dalla skill: tasso da leggere nel testo della call", "examined": False,
            "source_ref": None, "data_fonte": None, "fonti": []}


class FinancialChecker(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_declared_rate_stays_open_until_read(self):
        s = base(); declared(par(s), valore="70%", numero=70, unita="percentuale",
                             note=NOTE + ": «il tasso è del 70%»")
        s["aritmetica"] = []
        partial(s, "tasso detto e non letto")
        s["questions"] = [{"id": "q1", "text": "Può incollare la sezione del call document con il tasso?", "resolves": "p1"}]
        self.assertValid(s)
        s["outcome"], s["outcome_reason"] = "COMPLETO", None
        self.assertRejected(s, "COMPLETO")

    def test_rate_never_from_memory(self):
        s = base(); declared(par(s), valore="70%", numero=70, unita="percentuale"); s["aritmetica"] = []; partial(s)
        self.assertRejected(s, "mai a memoria")
        s = base(); par(s)["valore"] = "100% of the eligible costs"; par(s)["numero"] = 100
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); par(s)["numero"] = 70
        self.assertRejected(s, "non compare nel valore scritto")
        s = base(); voce(s)["descrizione"] = "costi di personale, al tasso standard"
        self.assertRejected(s, "importo o tasso fuori dai campi")
        s = base(); par(s).update(fonti_ids=[], documenti_ids=["d1"])
        self.assertRejected(s, "non in un documento dell'utente")

    def test_rate_slot_in_operational_sheet(self):
        s = base(); s["parametri"] = [par(s, "p2"), par(s, "p3")]; s["aritmetica"] = [ari(base(), "a1")]
        partial(s)
        self.assertRejected(s, "mancano: tasso_di_finanziamento")
        s["parametri"].append(slot("p9"))
        self.assertValid(s)
        t = copy.deepcopy(s); t["parametri"].append(slot("p8", "massimale"))
        self.assertRejected(t, "casella PROPOSTA solo per")
        t = copy.deepcopy(s); t["parametri"][-1]["valore"] = "60%"
        self.assertRejected(t, "PROPOSTA è una casella vuota")

    def test_budget_items_closed_when_declared_and_read_in_user_plan(self):
        s = base(); declared(voce(s), importo="EUR 300 000", numero=300000, unita="euro",
                             note=NOTE + ": «personale EUR 300 000»")
        self.assertValid(s)
        s = base(); voce(s).update(documenti_ids=[], fonti_ids=["f2"])
        self.assertRejected(s, "nel piano di budget fornito")

    def test_arithmetic_only_on_stated_values_and_shown_as_such(self):
        s = base(); ari(s, "a1")["risultato"] = 410000
        self.assertRejected(s, "diverso dall'aritmetica")
        s = base(); ari(s, "a1")["operandi"] = ["v1", "p3"]; ari(s, "a1")["risultato"] = 12300000
        self.assertRejected(s, "solo fra voci di budget")
        s = base(); ari(s, "a3")["descrizione"] = "percentuale p1 per la somma a1"
        self.assertRejected(s, "aritmetica sui valori indicati")
        s = base(); s["aritmetica"] = [ari(s, "a3"), ari(s, "a1")]
        self.assertRejected(s, "deve precederla")
        s = base(); ari(s, "a3")["operandi"] = ["p1", "p2", "a1"]; ari(s, "a3")["risultato"] = 48000
        self.assertRejected(s, "al massimo una percentuale")
        s = base(); ari(s, "a1")["operandi"] = ["v1", "x9"]
        self.assertRejected(s, "id di valori della scheda")

    def test_no_grant_claim_or_spend_judgement(self):
        def set_descr(t, text): ari(t, "a3")["descrizione"] = text
        self.assertFormulaRejected(base(), set_descr, (
            "aritmetica: contributo stimato", "aritmetica: grant spettante", "aritmetica: cofinanziamento a vostro carico",
            "aritmetica: riceverete questa somma", "aritmetica: spese ammissibili al contributo",
            "aritmetica: il costo è ammissibile"))
        for key in ("contributo_stimato", "quota_ue", "cofinanziamento", "fabbisogno"):
            s = base(); s["aritmetica"][2][key] = 1
            self.assertRejected(s, "campo")

    def test_conflict_single_form(self):
        s = base(); s["aritmetica"] = [ari(s, "a1")]
        conflict(par(s), "call document del 2026-11-05, sezione 4", "2026-11-05", "Funding rate: 60%",
                 "pagina del topic del 2026-12-01, campo Funding rate", "2026-12-01", "Funding rate: 70%",
                 nulls=("valore", "numero", "unita"))
        partial(s, "tasso in conflitto fra due testi")
        s["questions"] = [{"id": "q1", "text": "Quale testo fa fede per il tasso di finanziamento?", "resolves": "p1"}]
        self.assertRejected(s, "elencano entrambi i testi")  # seconda prova cieca UE, Tema 10
        par(s)["fonti_ids"] = ["f1", "f2"]
        self.assertValid(s)
        t = copy.deepcopy(s); t["aritmetica"] = [ari(base(), "a1"), ari(base(), "a3")]
        self.assertRejected(t, "solo valori DICHIARATO o VERIFICATO")
        t = copy.deepcopy(s); p = dict(copy.deepcopy(item(base(), "parametri", "p1")), id="p7"); t["parametri"].append(p)
        self.assertValid(t)
        t["parametri"].append(dict(copy.deepcopy(p), id="p8"))
        self.assertRejected(t, "già registrato")

    def test_missing_opportunity_blocks_without_arithmetic(self):
        s = unpasted(base(), keep_na=False); s["parametri"] = []; s["voci"] = []; s["aritmetica"] = []
        s["documenti"] = []; s["opportunita"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "opportunità non indicata"
        s["questions"] = [{"id": "q1", "text": "Quale call o topic deve riguardare la scheda?", "resolves": "opportunita"}]
        self.assertValid(s)


class ShowArithmetic(Base):
    def test_shows_formula_operands_and_warning(self):
        out = "\n".join(sa.lines(base()))
        self.assertIn("a3: p1 × a1 = 240.000,00 (aritmetica sui valori indicati, non un contributo spettante)", out)
        self.assertIn("p1: 60,00 % — «60% of the eligible costs (come scritto)» — VERIFICATO", out)
        self.assertIn("a1: risultato dell'operazione a1", out)

    def test_refuses_invalid_sheet(self):
        import io, contextlib, tempfile
        s = base(); ari(s, "a1")["risultato"] = 1
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump(s, f)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = sa.main(["show_arithmetic.py", f.name])
        pathlib.Path(f.name).unlink()
        self.assertEqual(rc, 1)
        self.assertIn("FAIL", buf.getvalue())
        self.assertNotIn("a1: v1 + v2", buf.getvalue())

    def test_no_operations(self):
        s = base(); s["aritmetica"] = []
        self.assertEqual(sa.lines(s), ["nessuna operazione nella scheda"])


if __name__ == "__main__":
    unittest.main()
