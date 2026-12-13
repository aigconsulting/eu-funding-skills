import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_application_planner as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-application-planner.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2027-03-10"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano elementi o termini da confermare"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def item(s, sec, iid):
    return next(x for x in s[sec] if x["id"] == iid)


def missing():
    return {"value": None, "status": "MANCANTE", "note": None, "examined": False, "source_ref": None,
            "data_fonte": None, "fonti": []}


def declared_el(iid, quote):
    return {"id": iid, "tipo": "allegato", "descrizione": "lettera di sostegno del comune", "condizione_come_scritta": None,
            "testo_letto": None, "riferimento_fonte": None, "fonti_ids": [], "documenti_ids": [], "status": "DICHIARATO",
            "note": f"{NOTE}: «{quote}»", "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}


def unpasted(s):
    for f in s["fonti_da_consultare"]:
        f.update(status="PROPOSTA", examined=False, testo_incollato=False, source_ref=None, data_fonte=None,
                 riferimento_fonte=None, note="indicata dall'utente e non incollata")
    return s


class Base(unittest.TestCase):
    def assertRejected(self, s, fragment):
        e = vv.validate(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(vv.validate(s), [])


class ApplicationPlanner(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_condition_and_deadline_only_as_written(self):
        s = base(); item(s, "elementi", "e1")["condizione_come_scritta"] = "massimo 15 pagine per la sezione 1"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); item(s, "termini", "t1")["termine_come_scritto"] = "15 September 2027, 17:00:00 Brussels time"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); item(s, "termini", "t2")["termine_come_scritto"] = "20 agosto 2027"
        self.assertRejected(s, "non compaiono nella citazione")

    def test_read_element_needs_call_model_or_guide(self):
        s = base(); e = item(s, "elementi", "e3"); e["fonti_ids"] = []
        self.assertRejected(s, "voce esaminata")
        s = base(); s["documenti"] = [{"id": "d1", "categoria": "documento_interno", "descrizione": "nota interna",
                                       "fornito": True, "status": "VERIFICATO", "note": "documento incollato ed esaminato",
                                       "examined": True, "source_ref": "nota interna del 2027-02-01", "data_fonte": "2027-02-01",
                                       "fonti": []}]
        e = item(s, "elementi", "e3"); e.update(fonti_ids=[], documenti_ids=["d1"], source_ref="nota interna del 2027-02-01, punto 2")
        self.assertRejected(s, "non in un documento dell'utente")

    def test_declared_element_stays_open(self):
        s = base(); s["elementi"].append(declared_el("e6", "serve anche la lettera di sostegno del comune"))
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "lettera di sostegno dichiarata e non letta nei testi")
        s["questions"] = [{"id": "q1", "text": "In quale testo della call è richiesta la lettera di sostegno?",
                           "resolves": "e6"}]
        self.assertValid(s)

    def test_internal_deadline_only_declared(self):
        s = base(); t = item(s, "termini", "t2")
        t.update(status="PROPOSTA", note="data interna suggerita dalla skill", termine_come_scritto=None)
        self.assertRejected(s, "un termine interno è solo quello fissato dall'utente")
        s = base(); t = item(s, "termini", "t1")
        t.update(status="DICHIARATO", testo_letto=None, riferimento_fonte=None, fonti_ids=[], examined=False,
                 source_ref=None, data_fonte=None, note=f"{NOTE}: «la scadenza è il 16 September 2027, 17:00:00 Brussels time»")
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "termine della call detto in chat e non letto")
        s["questions"] = [{"id": "q1", "text": "Può incollare il campo Deadline della pagina del topic?", "resolves": "t1"}]
        self.assertValid(s)

    def test_deadline_links(self):
        s = base(); item(s, "termini", "t1")["elementi_ids"] = ["e99"]
        self.assertRejected(s, "elementi_ids")
        s = base(); item(s, "termini", "t1")["tipo_termine"] = "termine_calcolato"
        self.assertRejected(s, "tipo_termine")

    def test_no_readiness_memory_formats_backward_dates_or_forecasts(self):
        for text in ("la domanda è pronta per l'invio", "di solito il limite è di 10 pagine in PDF",
                     "da preparare 3 settimane prima del termine", "allegati standard per questo programma",
                     "di norma è richiesta la lettera di sostegno", "la proposta sarà selezionata",
                     "potete inviare la domanda"):
            s = base(); e = item(s, "elementi", "e2")
            e.update(note=text, status="DA_CONFERMARE")
            partial(s)
            self.assertRejected(s, "formula di conclusione")
        s = base(); item(s, "termini", "t2")["cronoprogramma"] = "x"
        self.assertRejected(s, "campo")
        s = base(); item(s, "elementi", "e4")["descrizione"] = "dichiarazione firmata dal dott. Rossi"
        self.assertRejected(s, "dato personale")
        # Ammessi: la condizione come scritta nel testo letto e la descrizione di un modulo.
        s = base(); item(s, "elementi", "e1")["descrizione"] = "sezione 1 Excellence della parte B, in PDF"
        self.assertValid(s)

    def test_conflict_single_form(self):
        s = base(); t = item(s, "termini", "t1")
        t.update(status="CONFLITTO_FONTI", note="la pagina del topic e la guida riportano termini diversi", examined=True,
                 termine_come_scritto=None, testo_letto=None, data_fonte=None, fonti_ids=["f1", "f3"],
                 source_ref="pagina del topic del 2026-11-20, campo Deadline; guida del 2026-10-05, sezione 5",
                 fonti=[{"source_ref": "pagina del topic del 2026-11-20, campo Deadline", "examined": True,
                         "data_fonte": "2026-11-20", "riportato": "16 September 2027"},
                        {"source_ref": "guida del 2026-10-05, sezione 5", "examined": True, "data_fonte": "2026-10-05",
                         "riportato": "23 September 2027"}])
        partial(s, "termine in conflitto fra pagina del topic e guida")
        s["questions"] = [{"id": "q1", "text": "Quale testo fa fede per il termine di presentazione?", "resolves": "t1"}]
        self.assertValid(s)

    def test_not_applicable_read_element(self):
        s = base(); e = item(s, "elementi", "e5")
        e.update(status="NON_APPLICABILE", condizione_come_scritta=None,
                 note="l'utente dichiara nel messaggio: «il PIC lo abbiamo già validato»")
        self.assertValid(s)
        e["examined"] = False
        self.assertRejected(s, "examined")

    def test_missing_opportunity_blocks(self):
        s = unpasted(base()); s["elementi"] = []; s["termini"] = []
        s["opportunita"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "opportunità non indicata"
        s["questions"] = [{"id": "q1", "text": "A quale call o topic si riferisce la domanda?", "resolves": "opportunita"}]
        self.assertValid(s)
        s["elementi"] = [declared_el("e1", "serve la lettera di sostegno del comune")]
        self.assertValid(s)  # ciò che l'utente ha già dichiarato resta
        s["elementi"][0].update(status="PROPOSTA", note="elemento aperto dalla skill")
        self.assertRejected(s, "scheda bloccata")

    def test_examined_source_needs_elements(self):
        s = base(); s["elementi"] = []
        for t in s["termini"]:
            t["elementi_ids"] = []
        partial(s, "nessun elemento")
        self.assertRejected(s, "almeno un elemento letto")


if __name__ == "__main__":
    unittest.main()
