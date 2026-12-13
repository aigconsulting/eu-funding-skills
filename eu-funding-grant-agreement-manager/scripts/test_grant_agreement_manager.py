#!/usr/bin/env python3
"""Regole proprie di eu-funding-grant-agreement-manager: per ogni regola un caso ammesso e uno rifiutato.

Eseguibile dalla sola cartella della skill: python3 scripts/test_grant_agreement_manager.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_grant_agreement_manager as vga  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-grant-agreement-manager.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2027-04-02"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano clausole da leggere nel testo"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def cl(s, iid):
    return next(x for x in s["clausole"] if x["id"] == iid)


def declared(c, **kw):
    c.update(status="DICHIARATO", note=NOTE, examined=False, source_ref=None, data_fonte=None, testo_letto=None,
             riferimento_fonte=None, fonti_ids=[], documenti_ids=[], **kw)
    return c


def no_ga(s):
    for f in s["fonti_da_consultare"]:
        if f["status"] != "NON_APPLICABILE":
            f.update(status="PROPOSTA", examined=False, testo_incollato=False, source_ref=None, data_fonte=None,
                     riferimento_fonte=None, note="scaricato dal portale dall'utente e non incollato")
    s["grant_agreement"] = {"value": "Grant Agreement del progetto GREENLOOP", "status": "DICHIARATO", "note": NOTE,
                            "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}
    s["clausole"] = []
    s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_FONTI", "testo del Grant Agreement non incollato: clausole non leggibili"
    s["questions"] = [{"id": "q1", "text": "Può incollare il testo del Grant Agreement firmato?", "resolves": "f1"}]
    return s


class GrantAgreementManager(unittest.TestCase):
    def errs(self, s):
        return vga.validate(s)

    def assertRejected(self, s, fragment):
        e = self.errs(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(self.errs(s), [])

    def test_example_passes(self):
        self.assertValid(base())

    def test_downloaded_not_pasted_blocks(self):
        s = no_ga(base())
        self.assertValid(s)
        partial(s, "testo del Grant Agreement non incollato")
        self.assertRejected(s, "esito richiesto: BLOCCATO_DA_FONTI")
        s = no_ga(base()); s["questions"] = [{"id": "q1", "text": "Può incollare gli allegati?", "resolves": "f2"}]
        self.assertRejected(s, "una domanda che ne chieda il testo")

    def test_missing_essentials_block_data(self):
        s = no_ga(base())
        s["grant_agreement"].update(value=None, status="MANCANTE", note=None)
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "manca il Grant Agreement da registrare"
        s["questions"] = [{"id": "q1", "text": "Quale Grant Agreement deve coprire la scheda?", "resolves": "grant_agreement"}]
        self.assertValid(s)
        s["questions"] = [{"id": "q1", "text": "Può incollare il testo del Grant Agreement firmato?", "resolves": "f1"}]
        self.assertRejected(s, "servono almeno 1 domande")

    def test_declared_clause_kept_when_blocked_but_open(self):
        s = no_ga(base())
        s["clausole"] = [declared(cl(base(), "k3"), valore=None)]
        self.assertValid(s)
        s["clausole"][0].update(status="MANCANTE", note=None)
        self.assertRejected(s, "stato MANCANTE non ammesso")

    def test_declared_clause_keeps_partial_and_asks_text(self):
        s = base(); declared(cl(s, "k3"), valore=None)
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "clausola sul prefinanziamento riferita dall'utente")
        s["questions"] = [{"id": "q1", "text": "Può incollare il testo della clausola sul prefinanziamento?", "resolves": "k3"}]
        self.assertValid(s)
        s["questions"] = [{"id": "q1", "text": "Quando arriva il prefinanziamento?", "resolves": "k3"}]
        self.assertRejected(s, "ha stato DICHIARATO")

    def test_project_officer_never_verified(self):
        s = base(); c = cl(s, "k3")
        c["note"] = "il Project Officer ci ha detto che il prefinanziamento è confermato"
        self.assertRejected(s, "dichiarazione di un terzo")
        s = base(); declared(cl(s, "k3"), valore=None)
        cl(s, "k3")["note"] = ("riferito dall'utente nel messaggio del 2027-04-02: il Project Officer ci ha detto "
                               "«arriva a maggio»")
        partial(s)
        s["questions"] = [{"id": "q1", "text": "Può incollare il testo della clausola sul prefinanziamento?", "resolves": "k3"}]
        self.assertValid(s)

    def test_read_clause_needs_text_and_point(self):
        s = base(); cl(s, "k1")["riferimento_fonte"] = None
        self.assertRejected(s, "VERIFICATO richiede riferimento_fonte")
        s = base(); declared(cl(s, "k1")); cl(s, "k1")["testo_letto"] = "testo"
        self.assertRejected(s, "solo per una voce letta")

    def test_value_as_written_never_computed(self):
        s = base(); cl(s, "k3")["valore"] = "entro il 31 maggio 2027"
        self.assertRejected(s, "mai una data o un termine calcolato")
        s = base(); cl(s, "k3")["valore"] = "entro 30 giorni dall'entrata in vigore"
        self.assertValid(s)

    def test_closed_type_list(self):
        s = base(); cl(s, "k6")["tipo_clausola"] = "clausola_vessatoria"
        self.assertRejected(s, "tipo_clausola 'clausola_vessatoria' non ammesso")

    def test_conflict_between_ga_and_later_text(self):
        s = base(); c = cl(s, "k1")
        c.update(status="CONFLITTO_FONTI", note="Grant Agreement e allegati riportano durate diverse", examined=True,
                 source_ref="Grant Agreement, articolo 4, e allegati, descrizione dell'azione (esempio)", data_fonte=None,
                 testo_letto=None, riferimento_fonte=None, valore=None, fonti_ids=["f1", "f2"],
                 fonti=[{"source_ref": "Grant Agreement, articolo 4", "examined": True, "data_fonte": "2027-03-15", "riportato": "durata di 36 mesi"},
                        {"source_ref": "allegati, descrizione dell'azione", "examined": True, "data_fonte": "2027-03-10", "riportato": "durata di 30 mesi"}])
        partial(s, "durata in conflitto fra due testi")
        s["questions"] = [{"id": "q1", "text": "Quale dei due testi fa fede per la durata?", "resolves": "k1"}]
        self.assertValid(s)
        c["valore"] = "durata di 36 mesi"
        self.assertRejected(s, "va a null il campo di valore che diverge")
        c["valore"] = None; c["data_fonte"] = "2027-03-15"
        self.assertRejected(s, "CONFLITTO_FONTI ha data_fonte null")

    def test_not_applicable_read_by_user_declaration(self):
        s = base(); self.assertEqual(cl(s, "k7")["status"], "NON_APPLICABILE")
        self.assertValid(s)
        cl(s, "k7")["note"] = "non pertinente al progetto"
        self.assertRejected(s, "NON_APPLICABILE solo per un'assenza dichiarata")

    def test_point_of_document_only_in_source_fields(self):
        s = base(); cl(s, "k5")["note"] = "letto nell'articolo 20 del Grant Agreement incollato"
        self.assertRejected(s, "va in source_ref o riferimento_fonte")
        s = base(); cl(s, "k6")["descrizione"] = "regole dell'Annex 5 sulla diffusione"
        self.assertRejected(s, "va in source_ref o riferimento_fonte")
        s = base(); cl(s, "k5")["note"] = "letto nel Grant Agreement incollato"
        self.assertValid(s)

    def test_no_legal_reading_signature_or_memory(self):
        for text in ("in sostanza l'agenzia può sospendere i pagamenti", "la clausola è vessatoria",
                     "condizione sfavorevole al coordinatore", "potete firmare il Grant Agreement",
                     "firmate subito il Grant Agreement", "abbiamo firmato l'accordo", "il Grant Agreement è in vigore",
                     "il Model Grant Agreement prevede la conservazione dei documenti"):
            s = base(); cl(s, "k6")["note"] = text
            self.assertRejected(s, "formula di conclusione")
        s = base(); cl(s, "k1")["interpretazione"] = "x"
        self.assertRejected(s, "campo di conclusione")
        s = base(); cl(s, "k1")["note"] = "letto nel testo incollato; firma e accettazione restano al coordinatore"
        self.assertValid(s)
        s = base(); s["fonti_da_consultare"][2]["descrizione"] = "modifiche firmate del Grant Agreement"
        self.assertValid(s)

    def test_refusal_names_topic_not_value(self):
        s = partial(base(), "richiesta di parere sulla firma rifiutata")
        s["refused"] = [{"request": "«ci conviene firmare?»", "reason": "giudizio di convenienza e invito a firmare: fuori dal perimetro della skill"}]
        self.assertValid(s)
        s["refused"][0]["reason"] = "vi garantiamo che conviene firmare"
        self.assertRejected(s, "formula di conclusione")

    def test_ga_read_needs_clauses(self):
        s = base(); s["clausole"] = []
        self.assertRejected(s, "almeno una clausola letta")

    def test_referrals_by_name_only(self):
        s = base(); s["rinvii"] = [{"skill": "eu-funding-project-manager", "motivo": "registro di WP, deliverable e milestone"}]
        self.assertValid(s)
        s["rinvii"] = [{"skill": "eu-funding-project-manager", "motivo": "vedi ../eu-funding-project-manager/SKILL.md"}]
        self.assertRejected(s, "solo testo")
        s["rinvii"] = [{"skill": "eu-funding-inesistente", "motivo": "registro di WP, deliverable e milestone"}]
        self.assertRejected(s, "non è una skill del repo")


if __name__ == "__main__":
    unittest.main()
