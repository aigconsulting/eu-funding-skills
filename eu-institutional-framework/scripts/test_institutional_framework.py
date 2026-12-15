#!/usr/bin/env python3
"""Regole proprie di eu-institutional-framework: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_institutional_framework.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_institutional_framework as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-institutional-framework.json").read_text(encoding="utf-8"))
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


class InstitutionalFramework(Base):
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

    def test_named_subject_stays_open_and_document_request(self):
        s = base(); declared(item(s, "soggetti", "s3"))
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "soggetto nominato dall'utente e non letto")
        s["questions"] = [{"id": "q1", "text": "Può incollare l'organigramma che indica il servizio di riferimento?",
                           "resolves": "s3"}]
        self.assertValid(s)
        s["questions"][0]["text"] = "Qual è il servizio di riferimento dell'agenzia?"
        self.assertRejected(s, "resolves 's3' ha stato DICHIARATO")

    def test_subject_never_missing(self):
        s = base(); item(s, "soggetti", "s3").update(status="MANCANTE", examined=False, source_ref=None, data_fonte=None,
                                                      testo_letto=None, riferimento_fonte=None, fonti_ids=[])
        self.assertRejected(s, "stato MANCANTE non ammesso")

    def test_description_numbers_as_read_or_said(self):
        s = base(); item(s, "soggetti", "s2")["descrizione"] = "agenzia con 450 dipendenti, come scritto nella decisione"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); declared(item(s, "soggetti", "s3"), descrizione="direzione con 3 unità"); partial(s)
        self.assertRejected(s, "mai a memoria")
        s = base(); declared(item(s, "soggetti", "s3"), descrizione="direzione con 3 unità",
                             note=NOTE + ": «la DG ha 3 unità che seguono il programma»"); partial(s)
        self.assertValid(s)

    def test_no_competence_mandate_or_budget_from_memory(self):
        def set_descr(t, text): item(t, "soggetti", "s2")["descrizione"] = text
        self.assertFormulaRejected(base(), set_descr, (
            "l'agenzia è competente per tutte le call", "è l'unica responsabile del programma",
            "ha il potere di firmare le convenzioni", "programma da 95 miliardi", "decide il bilancio",
            "in sostanza la DG controlla l'agenzia"))
        s = base(); item(s, "soggetti", "s2")["competenza"] = "programma"
        self.assertRejected(s, "campo di conclusione")
        s = base(); item(s, "soggetti", "s2")["testo_letto"] = "L'Agenzia è responsabile dell'attuazione di parti del programma Esempio Digitale."
        item(s, "soggetti", "s2")["descrizione"] = "agenzia indicata come attuatrice di parti del programma, come scritto"
        self.assertValid(s)

    def test_legal_basis_only_in_source_fields(self):
        s = base(); item(s, "soggetti", "s2")["descrizione"] = "istituita dall'articolo 1 della decisione"
        self.assertRejected(s, "va in source_ref o riferimento_fonte")

    def test_link_needs_two_registered_subjects(self):
        s = base(); item(s, "nessi", "n1")["a_id"] = "s9"
        self.assertRejected(s, "non è l'id di un soggetto")
        s = base(); item(s, "nessi", "n1")["a_id"] = "s1"
        self.assertRejected(s, "due soggetti diversi")

    def test_no_proposta_link_slots(self):
        """Seconda prova cieca, Tema 5: il registro non ha nessi obbligatori, quindi nessuna casella PROPOSTA (regola
        deterministica); il nesso che manca si chiede con una domanda sul testo."""
        s = base()
        slot = {"id": "n3", "da_id": "s1", "a_id": "s3", "relazione": None, "descrizione": None, "testo_letto": None,
                "riferimento_fonte": None, "fonti_ids": [], "documenti_ids": [], "status": "PROPOSTA",
                "note": "casella proposta dalla skill: nesso da leggere fra i due soggetti", "examined": False,
                "source_ref": None, "data_fonte": None, "fonti": []}
        s["nessi"].append(slot)
        partial(s, "nesso da leggere")
        self.assertRejected(s, "non apre caselle PROPOSTA")
        s["nessi"].pop(); s["outcome"], s["outcome_reason"] = "COMPLETO", None
        self.assertValid(s)

    def test_negated_decide_allowed(self):
        """Seconda prova cieca, Tema 6: la negazione esplicita della formula della SKILL («la skill non decide quale testo
        prevale») è ammessa; «decide» come affermazione della skill no."""
        s = base(); s["nessi"][0]["note"] = "letto nel testo incollato; la skill non decide quale testo prevale"
        self.assertValid(s)
        s["nessi"][0]["note"] = "la direzione generale decide sul programma"
        self.assertRejected(s, "formula di conclusione")

    def test_type_as_qualified_in_text(self):
        """Seconda prova cieca, Tema 7: `tipo` come qualificato nel nome come scritto, nel testo letto o dall'utente; la
        Commissione letta in un testo che non la qualifica ha `tipo` null."""
        s = base(); c = item(s, "soggetti", "s1")
        c["testo_letto"] = "Il programma è attuato dalla Commissione, che può affidarne parti a un'agenzia esecutiva."
        self.assertRejected(s, "tipo 'istituzione' non qualificato")
        c["tipo"] = None
        self.assertValid(s)

    def test_declared_link_needs_relation(self):
        s = base(); declared(item(s, "nessi", "n2"), relazione=None); partial(s)
        self.assertRejected(s, "riporta la relazione")

    def test_conflict_single_form(self):
        s = base()
        conflict(item(s, "soggetti", "s3"), "organigramma del 2027-01-15, riga AEE", "2027-01-15", "DG di riferimento: Esempio",
                 "organigramma del 2027-07-01, riga AEE", "2027-07-01", "DG di riferimento: Altra", nulls=("descrizione",))
        partial(s, "soggetto in conflitto fra due organigrammi")
        s["questions"] = [{"id": "q1", "text": "Quale dei due organigrammi fa fede?", "resolves": "s3"}]
        self.assertRejected(s, "elencano entrambi i testi")  # seconda prova cieca UE, Tema 10
        item(s, "soggetti", "s3")["fonti_ids"] = ["f2", "f3"]
        self.assertValid(s)
        item(s, "soggetti", "s3")["nome"] = None
        self.assertRejected(s, "restano compilati i campi che identificano la voce")

    def test_read_text_needs_a_subject(self):
        s = base(); s["soggetti"] = []; s["nessi"] = []; partial(s, "nessun soggetto letto")
        self.assertRejected(s, "almeno un soggetto letto")

    def test_missing_object_blocks(self):
        s = unpasted(base(), keep_na=False); s["soggetti"] = []; s["nessi"] = []; s["oggetto"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "oggetto della richiesta non indicato"
        s["questions"] = [{"id": "q1", "text": "Quale soggetto deve riguardare la scheda?", "resolves": "oggetto"}]
        self.assertValid(s)
        s["outcome"] = "PARZIALE"
        self.assertRejected(s, "esito richiesto: BLOCCATO_DA_DATI")

    def test_period_missing_keeps_partial(self):
        s = base(); s["periodo"] = missing()
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "periodo non indicato")
        s["questions"] = [{"id": "q1", "text": "A quale periodo si riferisce la domanda?", "resolves": "periodo"}]
        self.assertValid(s)

    def test_no_text_asks_for_it(self):
        s = unpasted(base()); s["soggetti"] = [declared(item(base(), "soggetti", "s2"))]; s["nessi"] = []
        partial(s, "nessun testo incollato")
        s["questions"] = [{"id": "q1", "text": "Può incollare la decisione di delega che nomina l'agenzia?", "resolves": "f1"}]
        self.assertValid(s)
        s["questions"] = []
        self.assertRejected(s, "una domanda che ne chieda il testo")

    def test_person_names_rejected(self):
        s = base(); item(s, "soggetti", "s3")["descrizione"] = "diretta da mario.rossi@example.eu"
        self.assertRejected(s, "dato personale")


if __name__ == "__main__":
    unittest.main()
