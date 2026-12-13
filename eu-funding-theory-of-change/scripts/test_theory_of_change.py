#!/usr/bin/env python3
"""Regole proprie di eu-funding-theory-of-change: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_theory_of_change.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_theory_of_change as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-theory-of-change.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-10"
SLOT_NOTE = "casella proposta dalla skill, da compilare o confermare dall'utente"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano voci da compilare o da leggere nei testi"):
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


def meta(**kw):
    m = {"testo_letto": None, "riferimento_fonte": None, "fonti_ids": [], "documenti_ids": [], "status": "PROPOSTA",
         "note": SLOT_NOTE, "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}
    m.update(kw)
    return m


def slot(iid="p1", livello="impatto"):
    return dict(id=iid, livello=livello, descrizione=None, destinatari=None, **meta())


def link(iid="k1", da="a3", a="a5", **kw):
    out = dict(id=iid, da=da, a=a, meccanismo=None, assunzioni_ids=[], **meta())
    out.update(kw)
    return out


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


class TheoryOfChange(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_proposta_slot_and_link_keep_partial(self):
        s = base(); s["anelli"].append(slot()); s["collegamenti"].append(link(a="p1"))
        self.assertRejected(s, "COMPLETO incompatibile")
        self.assertValid(partial(s, "impatto e collegamento proposti da compilare"))
        get(s, "anelli", "p1")["descrizione"] = "riduzione delle emissioni"
        self.assertRejected(s, "casella vuota")
        s = partial(base()); s["collegamenti"].append(link(meccanismo="meno perdite"))
        self.assertRejected(s, "casella vuota")

    def test_proposed_links_only_forward_and_without_assumptions(self):
        s = partial(base()); s["collegamenti"].append(link(da="a5", a="a3"))
        self.assertRejected(s, "solo in avanti")
        s = partial(base()); s["collegamenti"].append(link(assunzioni_ids=["a6"]))
        self.assertRejected(s, "non porta assunzioni")
        s = partial(base()); s["collegamenti"].append(link(da="a6"))
        self.assertRejected(s, "è un'assunzione")

    def test_whole_chain_in_operative_sheet(self):
        s = base(); s["anelli"] = [a for a in s["anelli"] if a["livello"] != "impatto"]
        s["collegamenti"] = [c for c in s["collegamenti"] if c["a"] != "a5"]
        partial(s, "impatto non indicato")
        self.assertRejected(s, "catena intera")
        s["anelli"].append(slot())
        self.assertValid(s)

    def test_only_opinion_request_blocks_without_slots(self):
        s = unpasted(base()); s["anelli"] = []; s["collegamenti"] = []
        s["progetto"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "manca il progetto: richiesta di soli pareri"
        s["refused"] = [{"request": "«la logica del nostro progetto funziona?»", "reason": "giudizio sulla plausibilità della catena: fuori dal perimetro"}]
        s["questions"] = [{"id": "q1", "text": "Quale progetto deve descrivere la catena?", "resolves": "progetto"}]
        self.assertValid(s)
        s["anelli"] = [slot()]
        self.assertRejected(s, "scheda bloccata")

    def test_no_proven_causality_nor_promised_impact(self):
        self.assertFormulaRejected(lambda t, x: get(t, "collegamenti", "c3").__setitem__("meccanismo", x),
                                   ("il rivestimento dimostra che si risparmia acqua", "il rivestimento ridurrà le perdite",
                                    "nesso dimostrato dai dati", "sicuramente porta a minori perdite"))
        self.assertFormulaRejected(lambda t, x: get(t, "anelli", "a4").__setitem__("note", x),
                                   ("impatto garantito sul territorio", "la catena è plausibile", "logica d'intervento solida"))
        s = base(); get(s, "anelli", "a4")["note"] = NOTE + ": «i rivestimenti porteranno a ridurre le perdite nel distretto nord, a beneficio delle aziende del distretto»"
        self.assertValid(s)

    def test_numbers_only_as_read_or_said(self):
        s = base(); get(s, "anelli", "a3")["descrizione"] = "15 km di canali rivestiti nel distretto nord"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); get(s, "anelli", "a4")["descrizione"] = "riduzione del 30% delle perdite"
        self.assertRejected(s, "mai a memoria")

    def test_link_ends_exist(self):
        s = base(); get(s, "collegamenti", "c2")["a"] = "a9"
        self.assertRejected(s, "non è l'id di un anello")
        s = base(); get(s, "collegamenti", "c4")["assunzioni_ids"] = ["a3"]
        self.assertRejected(s, "non è un anello di livello assunzione")

    def test_conflict_between_two_drafts(self):
        s = base(); a = get(s, "anelli", "a3")
        a.update(status="CONFLITTO_FONTI", note="la bozza e la revisione riportano output diversi", examined=True,
                 source_ref="bozza, sezione 1.2, e revisione della bozza, sezione 1.2 (esempio)", data_fonte=None,
                 testo_letto=None, riferimento_fonte=None, destinatari=None, descrizione="canali rivestiti nel distretto nord",
                 fonti=[{"source_ref": "bozza, sezione 1.2", "examined": True, "data_fonte": "2026-11-30", "riportato": "12 km"},
                        {"source_ref": "revisione, sezione 1.2", "examined": True, "data_fonte": "2026-12-12", "riportato": "9 km"}])
        partial(s, "output dei rivestimenti in conflitto fra due testi")
        s["questions"] = [{"id": "q1", "text": "Quale dei due testi fa fede per l'output dei rivestimenti?", "resolves": "a3"}]
        self.assertValid(s)
        a["destinatari"] = "aziende"
        self.assertRejected(s, "va a null il campo di valore che diverge")
        a["descrizione"] = None  # Tema 11: il contenuto dell'anello diverge; livello e collegamenti lo identificano
        self.assertValid(s)

    def test_third_party_never_verified(self):
        s = base(); get(s, "collegamenti", "c2")["note"] = "il valutatore ci ha detto che il nesso regge"
        self.assertRejected(s, "dichiarazione di un terzo")


if __name__ == "__main__":
    unittest.main()
