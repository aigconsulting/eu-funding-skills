import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_post_submission_tracker as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-post-submission-tracker.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2028-01-20"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano eventi o termini da confermare"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def item(s, sec, iid):
    return next(x for x in s[sec] if x["id"] == iid)


def missing():
    return {"value": None, "status": "MANCANTE", "note": None, "examined": False, "source_ref": None,
            "data_fonte": None, "fonti": []}


def declared_event(iid, quote, data=None):
    return {"id": iid, "tipo_evento": "comunicazione_dell_ente", "descrizione": "comunicazione dell'ente sulla valutazione",
            "data_come_scritta": data, "testo_letto": None, "riferimento_fonte": None, "fonti_ids": [], "documenti_ids": [],
            "status": "DICHIARATO", "note": f"{NOTE}: «{quote}»", "examined": False, "source_ref": None,
            "data_fonte": None, "fonti": []}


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


class PostSubmissionTracker(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_dates_and_deadlines_only_as_written(self):
        s = base(); item(s, "eventi", "e2")["data_come_scritta"] = "13 January 2028"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); item(s, "termini", "t1")["termine_come_scritto"] = "by 11 February 2028"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); s["eventi"].append(declared_event("e4", "ci hanno scritto il 15 gennaio", "20 gennaio 2028"))
        partial(s)
        self.assertRejected(s, "non compaiono nella citazione")

    def test_declared_event_stays_open(self):
        s = base(); s["eventi"].append(declared_event("e4", "ci hanno scritto il 15 gennaio", "15 gennaio"))
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "comunicazione detta in chat e non letta")
        s["questions"] = [{"id": "q1", "text": "Può incollare la comunicazione dell'ente del 15 gennaio?", "resolves": "e4"}]
        self.assertValid(s)

    def test_deadline_links(self):
        s = base(); item(s, "termini", "t1")["eventi_ids"] = ["e99"]
        self.assertRejected(s, "eventi_ids")
        s = base(); item(s, "eventi", "e1")["tipo_evento"] = "esito_previsto"
        self.assertRejected(s, "tipo_evento")

    def test_no_forecasts_actions_or_monitoring(self):
        for text in ("l'esito arriverà a breve", "la proposta sarà finanziata", "esito positivo atteso",
                     "abbiamo inviato la risposta all'ente", "nessuna novità esiste", "ti avviserò appena esce l'esito",
                     "il silenzio equivale a rigetto", "la convenzione dovrebbe arrivare"):
            s = base(); item(s, "eventi", "e1")["note"] = text
            self.assertRejected(s, "formula di conclusione")
        for key in ("azioni_proposte", "promemoria", "previsione_esito", "scadenza_calcolata"):
            s = base(); item(s, "termini", "t1")[key] = "x"
            self.assertRejected(s, "campo")
        s = base(); item(s, "eventi", "e2")["descrizione"] = "comunicazione firmata dal dott. Rossi"
        self.assertRejected(s, "dato personale")

    def test_read_event_needs_pasted_text(self):
        s = base(); item(s, "eventi", "e1")["documenti_ids"] = []
        self.assertRejected(s, "voce esaminata")
        s = base(); s["eventi"] = []; s["termini"] = []
        partial(s, "nessun evento")
        self.assertRejected(s, "almeno un evento letto")

    def test_conflict_single_form(self):
        s = base(); e = item(s, "eventi", "e2")
        e.update(status="CONFLITTO_FONTI", note="la comunicazione e l'area del portale riportano date diverse",
                 data_come_scritta=None, testo_letto=None, data_fonte=None, documenti_ids=["d2"], fonti_ids=["f2"],
                 source_ref="comunicazione del 2028-01-12, primo paragrafo; area del portale consultata il 2028-01-19, riga di stato",
                 fonti=[{"source_ref": "comunicazione del 2028-01-12, primo paragrafo", "examined": True,
                         "data_fonte": "2028-01-12", "riportato": "12 January 2028"},
                        {"source_ref": "area del portale consultata il 2028-01-19, riga di stato", "examined": True,
                         "data_fonte": "2028-01-19", "riportato": "11 January 2028"}])
        partial(s, "data dell'esito in conflitto fra comunicazione e portale")
        s["questions"] = [{"id": "q1", "text": "Quale testo fa fede per la data della comunicazione dell'esito?",
                           "resolves": "e2"}]
        self.assertValid(s)

    def test_not_applicable(self):
        s = base(); t = item(s, "termini", "t1")
        t.update(status="NON_APPLICABILE", termine_come_scritto=None,
                 note="l'utente dichiara nel messaggio: «i dati dei partecipanti li abbiamo già completati»")
        self.assertValid(s)
        # Seconda prova cieca UE, Tema 11: il motivo del NON_APPLICABILE non apre un evento separato.
        u = copy.deepcopy(s); e = declared_event("e4", "li abbiamo già completati", None)
        e["tipo_evento"] = "risposta_dell_organizzazione"; u["eventi"].append(e)
        partial(u, "risposta detta in chat e non letta")
        self.assertRejected(u, "non aprono un evento dichiarato separato")
        t["examined"] = False
        self.assertRejected(s, "examined")

    def test_missing_proposal_blocks(self):
        s = unpasted(base()); s["eventi"] = []; s["termini"] = []; s["documenti"] = []
        s["proposta"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "proposta presentata non indicata"
        s["questions"] = [{"id": "q1", "text": "Quale proposta deve tenere il registro?", "resolves": "proposta"}]
        self.assertValid(s)
        s["eventi"] = [declared_event("e1", "ci hanno scritto il 15 gennaio", "15 gennaio")]
        self.assertValid(s)  # ciò che l'utente ha già dichiarato resta


if __name__ == "__main__":
    unittest.main()
