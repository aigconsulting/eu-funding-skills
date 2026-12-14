import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_submission_checker as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-submission-checker.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2027-09-12"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano controlli da confermare"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def ctrl(s, iid):
    return next(x for x in s["controlli"] if x["id"] == iid)


def missing():
    return {"value": None, "status": "MANCANTE", "note": None, "examined": False, "source_ref": None,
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


class SubmissionChecker(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_condition_only_as_written(self):
        s = base(); ctrl(s, "c1")["condizione_come_scritta"] = "massimo 15 pagine per la sezione 1"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); ctrl(s, "c4")["condizione_come_scritta"] = "15 September 2027, 17:00:00 Brussels time"
        self.assertRejected(s, "non compaiono nel testo letto")

    def test_requirement_read_in_call_not_in_files(self):
        s = base(); c = ctrl(s, "c2"); c["fonti_ids"] = []
        self.assertRejected(s, "non nei file del pacchetto")
        s = base(); c = ctrl(s, "c2")
        c.update(status="DICHIARATO", examined=False, testo_letto=None, riferimento_fonte=None, fonti_ids=[],
                 condizione_come_scritta=None, source_ref=None, data_fonte=None,
                 note=f"{NOTE}: «serve la tabella del budget»")
        partial(s)
        self.assertRejected(s, "si legge solo in un testo incollato")

    def test_finding_only_on_pasted_files(self):
        s = base(); c = ctrl(s, "c3")
        c.update(documenti_ids=[], riscontro="non_riscontrato")
        self.assertRejected(s, "solo sui file del pacchetto incollati ed esaminati")
        s = base(); ctrl(s, "c2")["evidenza"] = None
        self.assertRejected(s, "richiede evidenza")

    def test_declared_finding_stays_open(self):
        s = base(); c = ctrl(s, "c3")
        c.update(riscontro="dichiarato", documenti_ids=[], evidenza=None,
                 note=f"{NOTE}: «la dichiarazione d'onore l'abbiamo firmata ieri»")
        s["documenti"] = [d for d in s["documenti"] if d["id"] != "d3"]
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "firma della dichiarazione detta in chat e non letta")
        s["questions"] = [{"id": "q1", "text": "Può incollare la dichiarazione d'onore firmata?", "resolves": "c3"}]
        self.assertValid(s)
        c["note"] = "l'utente dice che è firmata"
        self.assertRejected(s, "nota con la citazione")

    def test_third_party_finding_keeps_read_requirement(self):
        # Seconda prova cieca UE, Tema 8: il riscontro riferito da un terzo è `dichiarato` e aperto; il requisito letto
        # nel testo incollato e datato resta VERIFICATO.
        s = base(); c = ctrl(s, "c3")
        c.update(riscontro="dichiarato", documenti_ids=[], evidenza=None,
                 note=f"{NOTE}: il coordinatore, secondo l'utente, ci ha detto che «la dichiarazione d'onore è firmata»")
        s["documenti"] = [d for d in s["documenti"] if d["id"] != "d3"]
        partial(s, "firma della dichiarazione riferita da un terzo e non letta")
        s["questions"] = [{"id": "q1", "text": "Può incollare la dichiarazione d'onore firmata?", "resolves": "c3"}]
        self.assertEqual(c["status"], "VERIFICATO")
        self.assertValid(s)
        c.update(riscontro="riscontrato", evidenza="firmata secondo il coordinatore")
        self.assertRejected(s, "solo sui file del pacchetto incollati ed esaminati")

    def test_deadline_without_comparison(self):
        s = base(); c = ctrl(s, "c4"); c.update(riscontro="riscontrato", evidenza="siete in anticipo")
        self.assertRejected(s, "un termine si riporta come scritto")
        for text in ("siete ancora in tempo", "mancano 4 giorni al termine"):
            s = base(); ctrl(s, "c4")["note"] = text
            self.assertRejected(s, "formula di conclusione")

    def test_no_readiness_memory_or_sending(self):
        for text in ("il pacchetto è pronto per l'invio", "potete inviare", "il pacchetto risulta completo",
                     "via libera all'invio", "di solito il limite è di 10 pagine in PDF", "la proposta sarà selezionata",
                     "la domanda è conforme"):
            s = base(); ctrl(s, "c2")["note"] = text
            self.assertRejected(s, "formula di conclusione")
        for key in ("pronta_per_invio", "conformita", "giorni_residui"):
            s = base(); ctrl(s, "c1")[key] = "x"
            self.assertRejected(s, "campo")
        s = base(); ctrl(s, "c3")["descrizione"] = "dichiarazione firmata dal dott. Rossi"
        self.assertRejected(s, "dato personale")

    def test_conflict_single_form(self):
        s = base(); c = ctrl(s, "c4")
        c.update(status="CONFLITTO_FONTI", note="la pagina del topic e la guida riportano termini diversi",
                 condizione_come_scritta=None, testo_letto=None, data_fonte=None, fonti_ids=["f1", "f2"],
                 source_ref="pagina del topic del 2026-11-20, campo Deadline; guida del 2026-10-05, sezione 5",
                 fonti=[{"source_ref": "pagina del topic del 2026-11-20, campo Deadline", "examined": True,
                         "data_fonte": "2026-11-20", "riportato": "16 September 2027"},
                        {"source_ref": "guida del 2026-10-05, sezione 5", "examined": True, "data_fonte": "2026-10-05",
                         "riportato": "23 September 2027"}])
        partial(s, "termine in conflitto fra pagina del topic e guida")
        s["questions"] = [{"id": "q1", "text": "Quale testo fa fede per il termine di presentazione?", "resolves": "c4"}]
        self.assertValid(s)

    def test_not_applicable(self):
        s = base(); c = ctrl(s, "c3")
        c.update(status="NON_APPLICABILE", riscontro=None, evidenza=None,
                 note="l'utente dichiara nel messaggio: «la dichiarazione d'onore non ci riguarda, la firma il coordinatore»")
        self.assertValid(s)
        c["examined"] = False
        self.assertRejected(s, "examined")

    def test_call_text_missing_blocks(self):
        s = unpasted(base()); s["controlli"] = []
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_FONTI", "testo della call o dell'avviso non incollato"
        s["questions"] = [{"id": "q1", "text": "Può incollare la pagina del topic con i requisiti?", "resolves": "f1"}]
        self.assertValid(s)

    def test_missing_package_blocks(self):
        s = unpasted(base()); s["controlli"] = []; s["documenti"] = []
        s["pacchetto"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "pacchetto da controllare non indicato"
        s["questions"] = [{"id": "q1", "text": "Quale versione della domanda deve esaminare la scheda?", "resolves": "pacchetto"}]
        self.assertValid(s)


if __name__ == "__main__":
    unittest.main()
