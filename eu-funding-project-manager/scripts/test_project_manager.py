#!/usr/bin/env python3
"""Regole proprie di eu-funding-project-manager: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_project_manager.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_project_manager as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-project-manager.json").read_text(encoding="utf-8"))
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


class ProjectManager(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_missing_essentials_block_data(self):
        s = unpasted(base()); s["voci"] = []; s["documenti"] = []
        s["progetto"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "manca il progetto da registrare"
        s["questions"] = [{"id": "q1", "text": "Quale progetto deve coprire il registro?", "resolves": "progetto"}]
        self.assertValid(s)
        s["outcome"] = "PARZIALE"
        self.assertRejected(s, "esito richiesto: BLOCCATO_DA_DATI")

    def test_blocked_sheet_opens_no_items(self):
        s = unpasted(base()); s["documenti"] = []
        s["progetto"] = {"value": None, "status": "DA_CONFERMARE", "note": "l'utente nomina due progetti senza dire quale (messaggio del 2027-04-02)", "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}  # con una voce dichiarata il progetto non è MANCANTE (Tema 2)
        s["voci"] = [declared(item(base(), "voci", "v2"), codice=None, data_prevista=None, avanzamento=missing())]
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "progetto da confermare fra i due nominati"
        s["questions"] = [{"id": "q1", "text": "Quale progetto deve coprire il registro?", "resolves": "progetto"}]
        s["voci"][0]["wp_id"] = None
        self.assertValid(s)
        s["voci"][0]["status"] = "MANCANTE"
        self.assertRejected(s, "stato MANCANTE non ammesso")

    def test_without_text_asks_for_it(self):
        s = unpasted(base()); s["documenti"] = []
        s["voci"] = [declared(item(base(), "voci", "v1"), avanzamento=missing())]
        partial(s, "descrizione dell'azione non incollata")
        s["questions"] = [{"id": "q1", "text": "Può incollare la descrizione dell'azione allegata al Grant Agreement?", "resolves": "f2"}]
        self.assertValid(s)
        s["questions"] = []
        self.assertRejected(s, "una domanda che ne chieda il testo")

    def test_code_without_title(self):
        """Tema 11: «il D1.1 è approvato»: basta il codice, il titolo non si inventa (project-manager 05)."""
        s = base(); v = s["voci"][0]
        v["titolo"] = None
        self.assertNotIn(True, ["titolo" in x and "reale richiesto" in x for x in vv.validate(s)])
        v["codice"] = None
        self.assertTrue(any("titolo o codice reale richiesto" in x for x in vv.validate(s)))

    def test_planned_date_as_written(self):
        s = base(); item(s, "voci", "v2")["data_prevista"] = "31 ottobre 2027"
        self.assertRejected(s, "mai una data o un termine calcolato")
        s = base(); item(s, "voci", "v2")["data_prevista"] = "consegna al mese 6"
        self.assertValid(s)
        s = base(); item(s, "voci", "v3")["note"] = "il mese 12 corrisponde all'aprile 2028"
        self.assertRejected(s, "formula di conclusione")

    def test_progress_from_portal_extract_only_if_provided(self):
        s = base(); item(s, "voci", "v2")["documenti_ids"] = []
        self.assertRejected(s, "avanzamento letto")
        s = base(); item(s, "voci", "v2")["avanzamento"] = {
            "value": "presentato", "status": "DICHIARATO", "note": "dichiarato nel messaggio dell'utente del 2027-11-05: «il D1.1 l'abbiamo presentato»",
            "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}
        self.assertValid(s)

    def test_progress_missing_keeps_partial(self):
        s = base(); item(s, "voci", "v3")["avanzamento"] = missing()
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "avanzamento della milestone non dichiarato")
        s["questions"] = [{"id": "q1", "text": "Qual è l'avanzamento della milestone MS1?", "resolves": "v3/avanzamento"}]
        self.assertValid(s)

    def test_no_delay_or_partner_judgement(self):
        def set_note(t, text): item(t, "voci", "v3")["note"] = text
        self.assertFormulaRejected(base(), set_note, (
            "la milestone è in ritardo", "il deliverable è slittato di un mese", "il partner tecnologico è inaffidabile",
            "performance del partner scarsa", "il WP1 è in linea con il cronoprogramma", "la MS1 verrà raggiunta a breve"))
        s = base(); item(s, "voci", "v1")["ritardo_giorni"] = 3
        self.assertRejected(s, "campo di conclusione")
        s = base(); item(s, "voci", "v3")["avanzamento"]["note"] = (
            "dichiarato nel messaggio dell'utente del 2027-11-05: «siamo in ritardo di due mesi sulla MS1»")
        self.assertValid(s)
        s = base(); item(s, "voci", "v2")["titolo"] = "rapporto sull'affidabilità del prototipo"
        self.assertValid(s)

    def test_wp_link_and_types(self):
        s = base(); item(s, "voci", "v2")["wp_id"] = "v3"
        self.assertRejected(s, "non è l'id di un work package")
        s = base(); item(s, "voci", "v2")["tipo_voce"] = "attivita_critica"
        self.assertRejected(s, "tipo_voce 'attivita_critica' non ammesso")

    def test_conflict_between_annex_and_plan(self):
        s = base(); v = item(s, "voci", "v2")
        v.update(status="CONFLITTO_FONTI", note="allegato e piano interno riportano mesi diversi", examined=True,
                 source_ref="allegati, tabella dei deliverable, e piano di progetto, cronoprogramma (esempio)", data_fonte=None,
                 testo_letto=None, riferimento_fonte=None, data_prevista=None,
                 fonti=[{"source_ref": "allegati, tabella dei deliverable", "examined": True, "data_fonte": "2027-03-15", "riportato": "mese 6"},
                        {"source_ref": "piano di progetto, cronoprogramma", "examined": True, "data_fonte": "2027-05-02", "riportato": "mese 8"}])
        partial(s, "mese del deliverable in conflitto fra due testi")
        s["questions"] = [{"id": "q1", "text": "Quale dei due testi fa fede per il mese del D1.1?", "resolves": "v2"}]
        self.assertValid(s)
        v["data_prevista"] = "mese 6"
        self.assertRejected(s, "va a null il campo di valore che diverge")

    def test_point_only_in_source_fields(self):
        s = base(); item(s, "voci", "v1")["note"] = "letto nell'Annex 1 incollato"
        self.assertRejected(s, "va in source_ref o riferimento_fonte")
        s = base(); item(s, "voci", "v1")["note"] = "letto nella descrizione dell'azione incollata"
        self.assertValid(s)

    def test_annex_read_needs_items(self):
        s = base(); s["voci"] = []
        self.assertRejected(s, "almeno una voce letta")


if __name__ == "__main__":
    unittest.main()
