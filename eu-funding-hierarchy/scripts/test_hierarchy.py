#!/usr/bin/env python3
"""Regole proprie di eu-funding-hierarchy: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_hierarchy.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_hierarchy as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-hierarchy.json").read_text(encoding="utf-8"))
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


def slot(iid, livello):
    return {"id": iid, "livello": livello, "denominazione": None, "codice": None, "descrizione": None,
            "testo_letto": None, "riferimento_fonte": None, "fonti_ids": [], "documenti_ids": [], "status": "PROPOSTA",
            "note": "casella proposta dalla skill: livello da leggere nella catena di metodo", "examined": False,
            "source_ref": None, "data_fonte": None, "fonti": []}


def only_topic(s):
    """Solo il topic letto: programma, work programme e call tolti con i loro nessi."""
    s["livelli"] = [item(s, "livelli", "l4")]
    s["nessi"] = []
    return s


class Hierarchy(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_period_never_from_document_date(self):
        # Seconda prova cieca UE, Tema 9: il periodo si legge dove il testo lo dichiara, mai dalla data del documento.
        s = base()
        s["periodo"] = {"value": "periodo di programmazione 2021-2027", "status": "VERIFICATO",
                        "note": "letto nel testo incollato, come scritto", "examined": True, "data_fonte": "2026-01-10",
                        "source_ref": "programma incollato dall'utente, adottato il 2026-01-10, sezione 1", "fonti": []}
        self.assertValid(s)
        s["periodo"]["value"] = "2026-01-10"
        self.assertRejected(s, "mai dalla data o dalla versione")
        s["periodo"].update(value="dal 2026", note="ricavato dalla data del documento incollato")
        self.assertRejected(s, "mai dalla data o dalla versione")

    def test_proposta_slots_only_for_method_chain(self):
        s = only_topic(base()); s["livelli"] += [slot("p1", "programma"), slot("p2", "work_programme"), slot("p3", "call")]
        partial(s, "livelli della catena da leggere")
        self.assertValid(s)
        t = copy.deepcopy(s); t["livelli"].append(slot("p4", "destination"))
        self.assertRejected(t, "casella PROPOSTA solo per un tipo obbligatorio")
        t = copy.deepcopy(s); t["livelli"].append(slot("p4", "topic"))
        self.assertRejected(t, "ha già una voce")
        t = copy.deepcopy(s); t["livelli"].append(slot("p4", "call"))
        self.assertRejected(t, "una sola casella PROPOSTA")
        t = copy.deepcopy(s); t["modalita_gestione"] = missing()
        self.assertRejected(t, "non ha tipi obbligatori")
        t = copy.deepcopy(s); t["modalita_gestione"] = fact_declared("concorrente")
        self.assertRejected(t, "casella PROPOSTA solo per un tipo obbligatorio")
        t = copy.deepcopy(s); t["livelli"][1]["codice"] = "EXMP-2027"
        self.assertRejected(t, "PROPOSTA è una casella vuota")
        # seconda prova cieca, Tema 5: nella scheda operativa la casella di un livello della catena senza voci non è facoltativa
        t = copy.deepcopy(s); t["livelli"] = [x for x in t["livelli"] if x.get("id") != "p3"]
        self.assertRejected(t, "manca per call")

    def test_level_needs_name_or_code_and_numbers_as_read(self):
        s = base(); item(s, "livelli", "l3")["codice"] = None
        self.assertRejected(s, "denominazione o codice reale richiesto")
        s = base(); item(s, "livelli", "l3")["codice"] = "EXMP-2028-05"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); declared(item(s, "livelli", "l4")); partial(s, "topic detto dall'utente")
        self.assertRejected(s, "mai a memoria")
        declared(item(s, "livelli", "l4"), note=NOTE + ": «il topic EXMP-2027-01-02 sui materiali circolari»")
        s["questions"] = [{"id": "q1", "text": "Può incollare la pagina del topic con il campo della call?", "resolves": "l4"}]
        self.assertValid(s)

    def test_links_between_read_or_declared_levels(self):
        s = base(); item(s, "nessi", "n3")["a_id"] = "l9"
        self.assertRejected(s, "non è l'id di un livello")
        s = only_topic(base()); s["livelli"].append(slot("p3", "call")); partial(s)
        s["nessi"] = [dict(item(base(), "nessi", "n3"), a_id="p3")]
        self.assertRejected(s, "è una casella PROPOSTA")

    def test_declared_alignment_never_verified(self):
        s = base(); item(s, "nessi", "n1")["relazione"] = "allineamento_dichiarato"
        self.assertRejected(s, "relazione detta dall'utente")
        s = base(); declared(item(s, "nessi", "n1"), relazione="allineamento_dichiarato",
                             note=NOTE + ": «per noi il work programme risponde al Green Deal»"); partial(s)
        self.assertValid(s)

    def test_no_amount_status_or_link_claims(self):
        def set_descr(t, text): item(t, "livelli", "l3")["descrizione"] = text
        self.assertFormulaRejected(base(), set_descr, (
            "call da 120 milioni", "la call è ancora aperta", "la call aprirà a breve", "il topic è parte del cluster 5",
            "discende direttamente dal piano strategico", "budget di 10.000 euro"))
        s = base(); item(s, "livelli", "l3")["budget"] = "10"
        self.assertRejected(s, "campo di conclusione")

    def test_management_mode_enum(self):
        s = base(); s["modalita_gestione"]["value"] = "mista"
        self.assertRejected(s, "non ammesso")

    def test_conflict_single_form(self):
        # Stessa coppia nei due testi, relazione detta in modo diverso: il nesso resta, in CONFLITTO_FONTI.
        s = base()
        conflict(item(s, "nessi", "n3"), "pagina del topic del 2026-12-01, campo Call", "2026-12-01",
                 "Topic EXMP-2027-01-02, call EXMP-2027-01",
                 "work programme del 2026-11-05, sezione 3", "2026-11-05", "la call EXMP-2027-01 comprende il topic EXMP-2027-01-02",
                 nulls=("relazione", "descrizione"))
        item(s, "nessi", "n3")["fonti_ids"] = ["f2", "f3"]
        partial(s, "nesso in conflitto fra due testi")
        s["questions"] = [{"id": "q1", "text": "Quale testo fa fede per il nesso fra topic e call?", "resolves": "n3"}]
        self.assertValid(s)

    def test_no_link_when_pair_changes(self):
        # Seconda prova cieca UE, Tema 10: due testi mettono il topic in due call diverse: nessun nesso topic → call;
        # il topic in CONFLITTO_FONTI con i due testi, le due call VERIFICATO ciascuna nel suo testo.
        s = base()
        s["livelli"].append(dict(copy.deepcopy(item(s, "livelli", "l3")), id="l5", codice="EXMP-2027-02",
                                 testo_letto="La call EXMP-2027-02 comprende il topic EXMP-2027-01-02.", fonti_ids=["f2"]))
        s["nessi"].append(dict(copy.deepcopy(item(s, "nessi", "n3")), id="n4", a_id="l5", fonti_ids=["f2"],
                               testo_letto="La call EXMP-2027-02 comprende il topic EXMP-2027-01-02."))
        self.assertRejected(s, "la coppia cambia fra i due testi")
        s["nessi"] = [n for n in s["nessi"] if n["id"] not in ("n3", "n4")]
        conflict(item(s, "livelli", "l4"), "pagina del topic del 2026-12-01", "2026-12-01", "Call: EXMP-2027-01",
                 "work programme del 2026-11-05, sezione 3", "2026-11-05", "la call EXMP-2027-02 comprende il topic",
                 nulls=("descrizione",))
        item(s, "livelli", "l4")["fonti_ids"] = ["f2", "f3"]
        partial(s, "topic collocato in due call diverse")
        s["questions"] = [{"id": "q1", "text": "Quale testo fa fede per la call del topic?", "resolves": "l4"}]
        self.assertValid(s)

    def test_missing_entry_point_blocks_without_slots(self):
        s = unpasted(base(), keep_na=False); s["livelli"] = []; s["nessi"] = []; s["oggetto"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "punto di ingresso non indicato"
        s["questions"] = [{"id": "q1", "text": "Quale topic deve riguardare la scheda?", "resolves": "oggetto"}]
        self.assertValid(s)
        s["livelli"] = [slot("p1", "programma")]
        self.assertRejected(s, "scheda bloccata")

    def test_read_text_needs_a_level(self):
        s = base(); s["livelli"] = [slot("p1", "programma")]; s["nessi"] = []; partial(s)
        self.assertRejected(s, "almeno un livello letto")

    def test_no_text_asks_for_it(self):
        s = unpasted(base()); s["nessi"] = []
        s["livelli"] = [declared(item(base(), "livelli", "l4"), note=NOTE + ": «il topic EXMP-2027-01-02 sui materiali circolari»"),
                        slot("p1", "programma"), slot("p2", "work_programme"), slot("p3", "call")]
        partial(s, "nessun testo incollato")
        s["questions"] = [{"id": "q1", "text": "Può incollare la pagina del topic?", "resolves": "f3"}]
        self.assertValid(s)
        s["questions"] = []
        self.assertRejected(s, "una domanda che ne chieda il testo")


if __name__ == "__main__":
    unittest.main()
