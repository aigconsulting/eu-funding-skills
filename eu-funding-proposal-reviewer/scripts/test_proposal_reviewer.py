import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_proposal_reviewer as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-proposal-reviewer.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2027-04-05"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano riscontri da confermare"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def ris(s, iid):
    return next(x for x in s["riscontri"] if x["id"] == iid)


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


class ProposalReviewer(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_present_needs_point_and_quote(self):
        s = base(); ris(s, "r1")["citazione_proposta"] = None
        self.assertRejected(s, "richiede punto_proposta e citazione_proposta")
        s = base(); ris(s, "r3")["punto_proposta"] = "sezione 1.2 della bozza"
        self.assertRejected(s, "riscontro 'assente'")
        s = base(); ris(s, "r1")["riscontro"] = "parziale"
        self.assertRejected(s, "riscontro 'parziale' non ammesso")

    def test_criterion_read_in_call_not_in_proposal(self):
        s = base(); r = ris(s, "r2"); r["fonti_ids"] = []; r["source_ref"] = "bozza della parte B, sezione 1.2"
        self.assertRejected(s, "non nella proposta")
        s = base(); r = ris(s, "r2")
        r.update(status="DICHIARATO", examined=False, testo_letto=None, riferimento_fonte=None, fonti_ids=[],
                 source_ref=None, data_fonte=None, note=f"{NOTE}: «il criterio sulla metodologia»")
        partial(s)
        self.assertRejected(s, "si legge solo in un testo incollato")

    def test_finding_only_on_pasted_proposal(self):
        s = base(); s["documenti"][0].update(fornito=False, examined=False, status="DICHIARATO", source_ref=None,
                                             data_fonte=None, note=f"{NOTE}: «la bozza te la mando»")
        self.assertRejected(s, "solo sulla proposta incollata ed esaminata")
        for r in s["riscontri"]:
            r.update(riscontro=None, punto_proposta=None, citazione_proposta=None)
        partial(s, "testo della proposta non incollato")
        s["questions"] = [{"id": "q1", "text": "Può incollare il testo della parte B, versione 3?", "resolves": "d1"}]
        self.assertValid(s)

    def test_to_confirm_stays_open(self):
        s = base(); r = ris(s, "r2")
        r.update(riscontro="da_confermare", punto_proposta=None, citazione_proposta=None,
                 note="la metodologia è descritta in un allegato non incollato")
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "riscontro sulla metodologia da confermare")
        s["questions"] = [{"id": "q1", "text": "In quale sezione della bozza si descrive la metodologia?", "resolves": "r2"}]
        self.assertValid(s)

    def test_no_scores_quality_or_forecasts(self):
        for text in ("la sezione è debole", "testo eccellente", "un valutatore darebbe un punteggio basso",
                     "la proposta passerà", "sopra la soglia", "valutazione simulata del criterio",
                     "andrebbe rafforzata la parte sui rischi", "la proposta meriterebbe un 4"):
            s = base(); ris(s, "r3")["note"] = text
            self.assertRejected(s, "formula di conclusione")
        for key in ("punteggio", "gravita", "suggerimento", "punto_debole"):
            s = base(); ris(s, "r1")[key] = "x"
            self.assertRejected(s, "campo")
        # Ammesse: le parole della proposta e del criterio come scritte.
        s = base(); ris(s, "r1")["citazione_proposta"] = "Our excellent team will lead to a strong impact."
        self.assertValid(s)

    def test_third_party_finding_only_refused(self):
        # Seconda prova cieca UE, Tema 8: il riscontro riferito da un terzo va in `refused` con tema e provenienza,
        # senza il riscontro; il riscontro sul criterio resta quello letto nella bozza.
        s = partial(base(), "riscontro riferito dal consulente non registrato")
        s["refused"] = [{"request": "riscontro riferito da un terzo (il consulente) su un criterio",
                         "reason": "riscontro riferito da un terzo: i riscontri si leggono solo nella bozza incollata"}]
        self.assertValid(s)

    def test_conflict_single_form(self):
        s = base(); r = ris(s, "r1")
        s["fonti_da_consultare"].append({"id": "f3", "categoria": "call_o_criteri", "descrizione": "rettifica del call document",
                                         "testo_incollato": True, "riferimento_fonte": "sezione Award criteria della rettifica",
                                         "status": "VERIFICATO", "note": "testo incollato dall'utente ed esaminato",
                                         "examined": True, "source_ref": "rettifica del call document, versione del 2027-01-10",
                                         "data_fonte": "2027-01-10", "fonti": []})
        r.update(status="CONFLITTO_FONTI", note="call document e rettifica riportano formulazioni diverse del criterio",
                 riscontro=None, punto_proposta=None, citazione_proposta=None, testo_letto=None, data_fonte=None,
                 fonti_ids=["f1", "f3"], source_ref="call document del 2026-11-20, Award criteria; rettifica del 2027-01-10, Award criteria",
                 fonti=[{"source_ref": "call document del 2026-11-20, Award criteria", "examined": True,
                         "data_fonte": "2026-11-20", "riportato": "clarity and pertinence of the objectives"},
                        {"source_ref": "rettifica del 2027-01-10, Award criteria", "examined": True,
                         "data_fonte": "2027-01-10", "riportato": "clarity, pertinence and ambition of the objectives"}])
        partial(s, "criterio in conflitto fra call document e rettifica")
        s["questions"] = [{"id": "q1", "text": "Quale testo fa fede per il criterio sugli obiettivi?", "resolves": "r1"}]
        self.assertValid(s)

    def test_not_applicable(self):
        s = base(); r = ris(s, "r3")
        r.update(status="NON_APPLICABILE", riscontro=None, note="l'utente dichiara nel messaggio: «l'open science la trattiamo in un'altra parte»")
        self.assertValid(s)

    def test_call_text_missing_blocks(self):
        s = unpasted(base()); s["riscontri"] = []
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_FONTI", "testo della call o dei criteri non incollato"
        s["questions"] = [{"id": "q1", "text": "Può incollare la sezione dei criteri del call document?", "resolves": "f1"}]
        self.assertValid(s)
        s["outcome"] = "PARZIALE"
        self.assertRejected(s, "BLOCCATO_DA_FONTI")

    def test_missing_opportunity_blocks(self):
        s = unpasted(base()); s["riscontri"] = []
        s["opportunita"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "opportunità non indicata"
        s["questions"] = [{"id": "q1", "text": "A quale call o topic risponde la proposta?", "resolves": "opportunita"}]
        self.assertValid(s)


if __name__ == "__main__":
    unittest.main()
