import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_call_finder as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-call-finder.json").read_text(encoding="utf-8"))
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


def topic(s):
    return item(s, "call", "c2")


def declared_topic(s, **kw):
    return declared(topic(s), tipo_di_invito=None, tipo_di_azione=None, procedura=None, stato_come_scritto=None,
                    apertura=None, scadenza=None, budget=None, descrizione=None, programma=None,
                    note=NOTE + ": «il topic EXMP-2027-01-02 sui materiali circolari»", **kw)


class CallFinder(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_named_topic_stays_open_until_read(self):
        s = unpasted(base()); s["call"] = [declared_topic(s)]
        partial(s, "topic nominato e non letto")
        s["questions"] = [{"id": "q1", "text": "Può incollare la pagina del topic?", "resolves": "f1"}]
        self.assertValid(s)
        t = copy.deepcopy(s); t["outcome"], t["outcome_reason"] = "COMPLETO", None
        self.assertRejected(t, "COMPLETO")

    def test_status_deadline_budget_only_as_read(self):
        for field, value in (("scadenza", "14 April 2027"), ("stato_come_scritto", "Open for submission"),
                             ("budget", "EUR 12 000 000"), ("apertura", "15 December 2026"), ("procedura", "Single-stage")):
            s = unpasted(base()); s["call"] = [declared_topic(s)]; topic(s)[field] = value
            partial(s, "topic nominato e non letto")
            s["questions"] = [{"id": "q1", "text": "Può incollare la pagina del topic?", "resolves": "f1"}]
            self.assertRejected(s, "solo come letto in un testo incollato")

    def test_values_as_written(self):
        s = base(); topic(s)["scadenza"] = "21 April 2027 17:00 Brussels time"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); topic(s)["budget"] = "EUR 15 000 000"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); topic(s)["codice"] = "EXMP-2028-05"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); topic(s)["tipo_di_invito"] = "grant"
        self.assertRejected(s, "non ammesso")
        s = base(); topic(s)["livello"] = "bando"
        self.assertRejected(s, "non ammesso")

    def test_call_type_as_written(self):
        """Seconda prova cieca, Tema 7: `tipo_di_invito` solo se il testo letto (o l'utente) lo scrive; altrimenti null."""
        s = base()
        self.assertValid(s)
        c = item(s, "call", "c2"); c["tipo_di_invito"] = "invito_a_presentare_proposte"
        self.assertRejected(s, "tipo_di_invito 'invito_a_presentare_proposte' non scritto")
        c["testo_letto"] = "Call for proposals. " + c["testo_letto"]
        self.assertValid(s)

    def test_needs_code_or_title(self):
        s = base(); topic(s)["codice"] = None; topic(s)["titolo"] = None
        self.assertRejected(s, "titolo o codice reale richiesto")

    def test_read_call_needs_official_text_not_user_document(self):
        s = base()
        s["documenti"] = [{"id": "d1", "categoria": "documento_interno", "descrizione": "nota interna sul topic",
                           "fornito": True, "status": "VERIFICATO", "note": "documento incollato dall'utente ed esaminato",
                           "examined": True, "source_ref": "nota interna incollata, del 2026-10-01, punto 1",
                           "data_fonte": "2026-10-01", "fonti": []}]
        topic(s).update(fonti_ids=[], documenti_ids=["d1"])
        self.assertRejected(s, "non in un documento dell'utente")

    def test_corrigendum_is_conflict_single_form(self):
        s = base()
        conflict(topic(s), "pagina del topic del 2026-12-01, campo Deadline", "2026-12-01",
                 "Opening: 15 December 2026; Deadline: 14 April 2027; Topic budget: EUR 12 000 000",
                 "rettifica del 2026-12-10, paragrafo 1", "2026-12-10", "Deadline extended to 28 April 2027",
                 nulls=("scadenza",))
        partial(s, "scadenza in conflitto fra pagina e rettifica")
        s["questions"] = [{"id": "q1", "text": "Quale testo fa fede per la scadenza del topic?", "resolves": "c2"}]
        # Seconda prova cieca UE, Tema 10: fonti_ids con entrambi i testi; i valori che non divergono restano nei loro
        # campi, con i numeri in ciò che i testi riportano.
        self.assertRejected(s, "elencano entrambi i testi")
        topic(s)["fonti_ids"] = ["f1", "f3"]
        self.assertValid(s)
        t = copy.deepcopy(s); topic(t)["budget"] = "EUR 13 500 000 (topic budget, come scritto)"
        self.assertRejected(t, "devono comparire in ciò che i testi riportano")
        t = copy.deepcopy(s); t["call"].append(dict(copy.deepcopy(item(base(), "call", "c2")), id="c3"))
        self.assertRejected(t, "una call, una voce")

    def test_no_status_from_today_choice_or_memory(self):
        def set_descr(t, text): topic(t)["descrizione"] = text
        self.assertFormulaRejected(base(), set_descr, (
            "la call è ancora aperta", "il topic è chiuso", "siamo nei termini", "topic coerente con il vostro progetto",
            "da approfondire per primo", "vi propongo il topic", "la call verrà pubblicata a breve"))
        s = base(); topic(s)["descrizione"] = "topic da 12 milioni"
        self.assertRejected(s, "importo di bilancio")
        for key in ("giorni_alla_scadenza", "coerenza", "monitoraggio", "stato_attuale"):
            s = base(); topic(s)[key] = "x"
            self.assertRejected(s, "campo di conclusione")

    def test_missing_object_blocks(self):
        s = unpasted(base(), keep_na=False); s["call"] = []; s["oggetto_ricerca"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "oggetto della ricerca non indicato"
        s["questions"] = [{"id": "q1", "text": "Quale call o topic deve riguardare la scheda?", "resolves": "oggetto_ricerca"}]
        self.assertValid(s)
        t = copy.deepcopy(s); t["call"] = [declared_topic(base())]
        self.assertValid(t)

    def test_empty_register_is_open(self):
        s = unpasted(base()); s["call"] = []; partial(s, "nessuna call nominata o letta")
        s["questions"] = [{"id": "q1", "text": "Quale call o topic deve riguardare la scheda?", "resolves": "call"},
                          {"id": "q2", "text": "Può incollare la pagina del topic?", "resolves": "f1"}]
        self.assertValid(s)

    def test_read_text_needs_an_item(self):
        s = base(); s["call"] = []; partial(s, "registro vuoto")
        self.assertRejected(s, "almeno la call")

    def test_rettifiche_not_applicable_by_declaration(self):
        s = base(); f = s["fonti_da_consultare"][2]
        f.update(status="NON_APPLICABILE", testo_incollato=False, examined=False, source_ref=None, data_fonte=None,
                 riferimento_fonte=None, note="l'utente dichiara nel messaggio: «non ci sono rettifiche pubblicate»")
        self.assertValid(s)


    def test_page_opened_with_reading_tool_counts_as_read(self):
        s = base()
        f = item(s, "fonti_da_consultare", "f1")
        url = "https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/opportunities/topic-details/exmp-2027-01-02"
        f.update(source_ref=url + ", campi General information e Topic budget", data_fonte="2026-12-17",
                 note="pagina aperta con lo strumento di lettura web; data di consultazione")
        for c in s["call"]:
            if "f1" in c["fonti_ids"]:
                c["source_ref"] = f["source_ref"]
        self.assertValid(s)
        # Una pagina trovata ma non aperta resta PROPOSTA e non regge una voce letta.
        unpasted(s, keep_na=True)
        self.assertTrue(vv.validate(s))

if __name__ == "__main__":
    unittest.main()
