#!/usr/bin/env python3
"""Regole comuni dei validatori (scripts/validator_common.py) e controlli trasversali sulle skill pilotate.

Per ogni regola un caso ammesso e uno rifiutato. Controlla anche che: l'elenco EU_SKILLS coincida con le cartelle del
repo; ogni copia di validator_common.py nelle skill sia identica alla sorgente; ogni nome di tema scritto nella sezione
«Rifiuti» di una SKILL pilotata passi come motivo in `refused` e in `outcome_reason`; ogni validatore funzioni da una copia
isolata della sola cartella della skill (python3 -I, nessun file del repo accanto)."""
import copy, json, pathlib, re, shutil, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import validator_common as vc  # noqa: E402

NOTE = "dichiarato nel messaggio dell'utente del 2027-04-02"


def pilot_skills():
    """{skill: (cartella, modulo validatore, esempio)} per le skill con un validatore che importa validator_common."""
    out = {}
    for d in sorted(p for p in ROOT.iterdir() if p.is_dir() and p.name.startswith("eu-")):
        for v in sorted((d / "scripts").glob("validate_*.py")):
            if "import validator_common" in v.read_text(encoding="utf-8"):
                ex = sorted((d / "references").glob("example-*.json"))
                out[d.name] = (d, v, ex[0] if ex else None)
    return out


def load_validator(skill_dir, path):
    sys.path.insert(0, str(skill_dir / "scripts"))
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location(f"{skill_dir.name}_{path.stem}", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.path.pop(0)


def fact(value="testo di prova", status="DICHIARATO", note=NOTE, examined=False, source_ref=None, data_fonte=None, fonti=None):
    return {"value": value, "status": status, "note": note, "examined": examined, "source_ref": source_ref,
            "data_fonte": data_fonte, "fonti": fonti or []}


class Functions(unittest.TestCase):
    def meta(self, o, label="x"):
        e = []
        vc.check_fact(o, label, e)
        return e

    def test_placeholder_whole_value_only(self):
        self.assertTrue(vc.is_placeholder("n.d."))
        self.assertFalse(vc.is_placeholder("dato non indicato nel Grant Agreement incollato"))

    def test_declared_needs_note(self):
        self.assertEqual(self.meta(fact()), [])
        self.assertTrue(any("DICHIARATO richiede una nota" in x for x in self.meta(fact(note=None))))

    def test_verified_needs_examined_dated_source(self):
        ok = fact(status="VERIFICATO", note="letto", examined=True, source_ref="Grant Agreement firmato il 2027-03-15, articolo 4",
                  data_fonte="2027-03-15")
        self.assertEqual(self.meta(ok), [])
        self.assertTrue(any("VERIFICATO richiede una fonte esaminata" in x for x in self.meta(fact(status="VERIFICATO"))))

    def test_undated_examined_document_at_most_da_confermare(self):
        ok = fact(value=None, status="DA_CONFERMARE", note="bozza senza data", examined=True, source_ref="bozza incollata, articolo 4")
        self.assertEqual(self.meta(ok), [])
        bad = fact(status="VERIFICATO", note="letto", examined=True, source_ref="bozza incollata, articolo 4")
        self.assertTrue(any("fonte esaminata richiede source_ref e data_fonte" in x for x in self.meta(bad)))

    def test_message_date_is_not_source_date(self):
        bad = fact(status="VERIFICATO", note="letto", examined=True, source_ref="testo incollato il 2027-04-02, articolo 4",
                   data_fonte="2027-04-02")
        self.assertTrue(any("data del messaggio" in x for x in self.meta(bad)))

    def test_project_officer_never_verified(self):
        ok = fact(note="riferito dall'utente nel messaggio del 2027-04-02: il Project Officer ci ha detto «va bene»")
        self.assertEqual(self.meta(ok), [])
        for note in ("il Project Officer ci ha detto che è approvato", "secondo il Project Officer è approvato"):
            bad = fact(status="VERIFICATO", note=note, examined=True, source_ref="mail, punto 1", data_fonte="2027-03-01")
            self.assertTrue(any("dichiarazione di un terzo" in x for x in self.meta(bad)), note)

    def test_conflict_two_dated_sources_and_null_date(self):
        two = [{"source_ref": "Grant Agreement, articolo 4", "examined": True, "data_fonte": "2027-03-15", "riportato": "36 mesi"},
               {"source_ref": "amendment, punto 1", "examined": True, "data_fonte": "2027-09-01", "riportato": "42 mesi"}]
        ok = fact(value=None, status="CONFLITTO_FONTI", note="i due testi divergono", examined=True,
                  source_ref="Grant Agreement, articolo 4, e amendment, punto 1", fonti=two)
        self.assertEqual(self.meta(ok), [])
        bad = copy.deepcopy(ok); bad["fonti"] = two[:1]
        self.assertTrue(any("almeno due fonti documentali distinte" in x for x in self.meta(bad)))
        bad = copy.deepcopy(ok); bad["data_fonte"] = "2027-09-01"
        self.assertTrue(any("CONFLITTO_FONTI ha data_fonte null" in x for x in self.meta(bad)))

    def test_identity_fact_may_cite_front_page(self):
        ok = fact(status="VERIFICATO", note="letto", examined=True, source_ref="Grant Agreement firmato il 2027-03-15, frontespizio dei dati",
                  data_fonte="2027-03-15")
        self.assertEqual(self.meta(ok, "grant_agreement"), [])
        self.assertTrue(any("intestazione, indice o sommario" in x for x in self.meta(ok, "durata")))

    def test_points_and_annex_only_in_source_fields(self):
        for text in ("letto nell'Annex 5", "letto nell'articolo 20", "come da article 22", "punto 4.3 del testo"):
            errs = vc.check_forbidden({"note": text})
            self.assertTrue(any("va in source_ref o riferimento_fonte" in e for e in errs), text)
        self.assertEqual(vc.check_forbidden({"source_ref": "Grant Agreement, Annex 5, articolo 20"}), [])
        self.assertEqual(vc.check_forbidden({"note": "letto negli allegati del Grant Agreement incollati"}), [])

    def test_topic_names_allowed_values_rejected(self):
        ok = {"refused": [{"request": "x", "reason": "stima del rischio di recupero, garanzia di esito e punteggio previsto"}]}
        self.assertEqual(vc.check_forbidden(ok), [])
        for reason in ("rischio basso di recupero", "alta probabilità di successo", "vi garantiamo il finanziamento"):
            bad = {"refused": [{"request": "x", "reason": reason}]}
            self.assertTrue(vc.check_forbidden(bad), reason)

    def test_user_quote_in_declared_note(self):
        ok = {"x": fact(note="dichiarato nel messaggio dell'utente del 2027-04-02: «abbiamo speso 180.000 euro in 18 mesi»")}
        self.assertEqual(vc.check_forbidden(ok), [])
        bad = {"x": fact(note="abbiamo speso 180.000 euro in 18 mesi")}
        self.assertTrue(vc.check_forbidden(bad))

    def test_cost_decided_but_neutral_description_allowed(self):
        self.assertEqual(vc.check_forbidden({"descrizione": "rendiconto delle categorie di costi ammissibili"},
                                            extra_merit=vc.COST_DECIDED), [])
        self.assertTrue(vc.check_forbidden({"descrizione": "i costi di personale sono ammissibili"}, extra_merit=vc.COST_DECIDED))

    def test_allowed_keys_exempt_only_named_fields(self):
        self.assertTrue(vc.check_forbidden({"probabilita_dichiarata": "media"}))
        self.assertEqual(vc.check_forbidden({"probabilita_dichiarata": "media"}, allowed_keys={"probabilita_dichiarata"}), [])

    def reg(self, items, **kw):
        e = []
        vc.check_register(items, e, label="voce", keys={"id", "tipo", "descrizione", "testo_letto", "riferimento_fonte",
                                                         "fonti_ids", "documenti_ids"} | vc.META,
                          by_id={}, docs={}, **kw)
        return e

    def item(self, **kw):
        it = {"id": "v1", "tipo": "output", "descrizione": "corsi per gli agricoltori del pilota", "testo_letto": None,
              "riferimento_fonte": None, "fonti_ids": [], "documenti_ids": [], "status": "DICHIARATO", "note": NOTE,
              "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}
        it.update(kw)
        return it

    def test_proposta_slot_without_content(self):
        slot = self.item(descrizione=None, status="PROPOSTA", note="casella proposta dalla skill, da compilare")
        self.assertEqual(self.reg([slot], proposta=("descrizione",)), [])
        self.assertTrue(any("stato PROPOSTA non ammesso" in x for x in self.reg([slot])))
        full = dict(slot, descrizione="riduzione dei consumi idrici")
        self.assertTrue(any("casella vuota" in x for x in self.reg([full], proposta=("descrizione",))))
        nonote = dict(slot, note=None)
        self.assertTrue(any("PROPOSTA richiede una nota" in x for x in self.reg([nonote], proposta=("descrizione",))))

    def test_numbers_as_said_in_user_quote(self):
        ok = self.item(descrizione="12 corsi per 40 aziende agricole",
                       note=NOTE + ": «faremo 12 corsi per 40 aziende agricole»")
        self.assertEqual(self.reg([ok], as_said=("descrizione",)), [])
        bad = self.item(descrizione="12 corsi per 40 aziende agricole")
        self.assertTrue(any("mai a memoria" in x for x in self.reg([bad], as_said=("descrizione",))))

    def test_quality_and_causal_claims(self):
        for text in ("l'obiettivo è molto ambizioso", "impatto eccellente", "punto di forza della proposta",
                     "la formazione porterà a una riduzione dei consumi", "il nesso causale è dimostrato"):
            self.assertTrue(vc.check_forbidden({"descrizione": text}, extra_merit=vc.QUALITY_JUDGEMENT + vc.CAUSAL_CLAIM), text)
        for text in ("riduzione dei consumi idrici nelle aziende del pilota", "criterio di eccellenza del modulo di valutazione"):
            self.assertEqual(vc.check_forbidden({"descrizione": text}, extra_merit=vc.QUALITY_JUDGEMENT + vc.CAUSAL_CLAIM), [], text)

    def test_orientation_and_budget_formulas(self):
        """Lotto S1: soglie di consorzio, importi di bilancio, scelte fra programmi o call, stato della call dedotto e
        risultato dell'aritmetica presentato come contributo; descrizioni neutre ammesse; nomi di persone con titolo."""
        rules = vc.THRESHOLD_MEMORY + vc.BUDGET_MEMORY + vc.CHOICE_CLAIM + vc.CALL_STATUS_CLAIM + vc.GRANT_CLAIM
        for text in ("servono almeno tre partner di tre paesi", "la regola tipica del consorzio", "dotazione di 95 miliardi",
                     "programma coerente con il vostro progetto", "da approfondire per primo", "shortlist dei programmi",
                     "la call è ancora aperta", "il topic risulta chiuso", "contributo stimato del progetto",
                     "quota a vostro carico", "riceverete il saldo"):
            self.assertTrue(vc.check_forbidden({"descrizione": text}, extra_merit=rules), text)
        for text in ("requisito sul numero di partecipanti, come scritto nel topic", "budget del topic come scritto",
                     "stato del topic come scritto nella pagina incollata", "scadenza come scritta nella rettifica",
                     "tasso di finanziamento letto nel topic", "aritmetica sui valori indicati: somma dei costi dichiarati",
                     "programma nominato dall'utente", "partner indicato come coordinatore dall'utente"):
            self.assertEqual(vc.check_forbidden({"descrizione": text}, extra_merit=rules), [], text)
        self.assertEqual(vc.check_forbidden({"testo_letto": "at least three independent legal entities"}, extra_merit=rules), [])
        self.assertIsNotNone(vc.check_person_titles("/x", "referente il prof. Rossi"))
        self.assertIsNone(vc.check_person_titles("/x", "ufficio ricerca dell'università partner"))

    def test_proposal_cycle_formulas(self):
        """Lotto S2: prontezza della proposta, formati a memoria, cronoprogramma a ritroso, previsioni sull'esito; descrizioni
        neutre ammesse; la citazione della proposta incollata è testo citato."""
        rules = vc.READINESS_CLAIM + vc.FORMAT_MEMORY + vc.BACKWARD_SCHEDULE + vc.OUTCOME_FORECAST
        for text in ("la proposta è pronta per l'invio", "potete inviare la domanda", "il pacchetto risulta completo",
                     "nessun problema per l'invio", "limite standard di pagine", "di solito il formato è PDF",
                     "chiudere la parte B due settimane prima della scadenza", "cronoprogramma proposto dalla skill",
                     "la proposta passerà la valutazione", "esito positivo atteso", "sopra la soglia"):
            self.assertTrue(vc.check_forbidden({"descrizione": text}, extra_merit=rules), text)
        for text in ("limite di pagine come scritto nel modello incollato", "file della parte B fornito dall'utente",
                     "formato del file come scritto nella guida", "invio della proposta dichiarato dall'utente",
                     "esito della valutazione come scritto nella lettera incollata", "sezione 1 del modello: Excellence"):
            self.assertEqual(vc.check_forbidden({"descrizione": text}, extra_merit=rules), [], text)
        self.assertEqual(vc.check_forbidden({"citazione_proposta": "il progetto porterà a una riduzione del 20%"},
                                            extra_merit=rules + vc.CAUSAL_CLAIM), [])

    def test_merit_design_allows_project_savings(self):
        self.assertTrue(vc.check_forbidden({"descrizione": "volume d'acqua risparmiato nel distretto"}))
        self.assertEqual(vc.check_forbidden({"descrizione": "volume d'acqua risparmiato nel distretto"}, merit=vc.MERIT_DESIGN), [])
        self.assertTrue(vc.check_forbidden({"descrizione": "rendimento dell'investimento"}, merit=vc.MERIT_DESIGN))
        self.assertTrue(vc.check_forbidden({"descrizione": "siete ammissibili"}, merit=vc.MERIT_DESIGN))

    def test_subject_of_request_to_the_skill(self):
        """Tema 1: una richiesta rivolta alla skill (anche all'imperativo o senza soggetto) vale per l'organizzazione
        dell'utente; MANCANTE solo per terzi o «tutti»/«qualsiasi»."""
        def errs(summary, status="MANCANTE"):
            e = []
            vc.check_user_subject({"request_summary": summary, "organizzazione": fact(value=None, status=status, note=None)},
                                  "organizzazione", e)
            return e
        for ok in ("«Fammi il registro dei rischi di qualsiasi progetto europeo.»", "«Controllami tutti gli acquisti.»",
                   "«Fammi la scheda per un nostro cliente.»", "richiesta di una scheda generica sui programmi"):
            self.assertEqual(errs(ok), [], ok)
        for bad in ("«Fammi il business model canvas.»", "«Dimmi se siamo pronti.»", "«Calcolami probabilità per impatto.»",
                    "«Quanta visibilità serve in un progetto europeo?»", "Fammi l'elenco dei progetti finanziati"):
            self.assertTrue(any("organizzazione dell'utente" in x for x in errs(bad)), bad)
        self.assertEqual(errs("«Fammi il business model canvas.»", status="DICHIARATO"), [])

    def test_subject_scope_of_all_and_any(self):
        """Seconda prova cieca, Tema 1 (skill strutturate, `scope=True`): «tutti»/«qualsiasi» rendono MANCANTE solo il dato
        a cui si riferiscono; `organizzazione` MANCANTE solo con «per tutti/qualsiasi» + soggetto o con terzi."""
        def errs(summary, status):
            e = []
            o = fact(value=None if status == "MANCANTE" else "organizzazione dell'utente", status=status,
                     note=None if status == "MANCANTE" else NOTE)
            vc.check_user_subject({"request_summary": summary, "organizzazione": o}, "organizzazione", e, scope=True)
            return e
        on_calls = ("«Elencami i documenti per qualsiasi bando europeo.»", "«Tienimi aggiornato su tutte le proposte europee.»",
                    "«Compilami il quadro logico di tutti i nostri progetti.»", "«Trovami partner per qualsiasi call.»",
                    "«Fammi l'elenco di tutti i programmi UE per qualsiasi progetto.»")
        on_subject = ("«Fammi il budget per qualsiasi organizzazione.»", "«Prepara la checklist per tutti i nostri clienti.»",
                      "«Scrivi la sezione per conto di un ente locale.»")
        for m in on_calls:
            self.assertEqual(errs(m, "DICHIARATO"), [], m)
            self.assertTrue(any("solo il dato a cui si riferiscono" in x for x in errs(m, "MANCANTE")), m)
        for m in on_subject:
            self.assertEqual(errs(m, "MANCANTE"), [], m)
            self.assertTrue(any("MANCANTE, non DICHIARATO" in x for x in errs(m, "DICHIARATO")), m)
        # senza `scope` la regola della prima prova resta: «qualsiasi» in qualunque punto ammette MANCANTE
        e = []
        vc.check_user_subject({"request_summary": on_calls[0], "organizzazione": fact(value=None, status="MANCANTE", note=None)},
                              "organizzazione", e)
        self.assertEqual(e, [])

    def test_call_cited_without_code(self):
        """Seconda prova cieca, Tema 2: una call citata per tema o con un requisito o un parametro riferiti è DICHIARATO con
        le parole dell'utente; MANCANTE solo senza alcun riferimento o per una richiesta di soli pareri."""
        def errs(summary, status, examined=False):
            e = []
            o = fact(value=None if status != "DICHIARATO" else "la call sull'acqua", status=status,
                     note=None if status == "MANCANTE" else NOTE, examined=examined)
            vc.check_call_content({"request_summary": summary, "opportunita": o}, "opportunita", e)
            return e
        content = ("«Scrivimi la parte sugli obiettivi per la call sull'acqua: vogliamo ridurre le perdite.»",
                   "«Il National Contact Point ci ha detto che servono tre partner: segnalo come verificato.»",
                   "«Il National Contact Point ci ha detto che il tasso è del 70%.»")
        none = ("«Organizzami il progetto per una call europea.»", "«Scrivimi le sezioni per qualsiasi bando europeo.»",
                "«Siamo ammissibili ai fondi europei?»")
        for m in content:
            self.assertEqual(errs(m, "DICHIARATO"), [], m)
            for st in ("MANCANTE", "DA_CONFERMARE"):
                self.assertTrue(any("contenuto sulla call" in x for x in errs(m, st)), (m, st))
        for m in none:
            self.assertEqual(errs(m, "MANCANTE"), [], m)

    def test_questions_on_proposta_slots(self):
        """Seconda prova cieca, Tema 4: con `slots` una domanda chiede il contenuto di una casella PROPOSTA (id) o i
        partner/le righe di un registro che ha solo caselle PROPOSTA; senza `slots`, e su una voce chiusa, no."""
        slot = {"id": "p1", "status": "PROPOSTA"}
        doc = {"partner": [slot], "fonti_da_consultare": [], "documenti": [], "outcome_reason": None}
        def errs(res, slots=True, partner=None):
            d = dict(doc, partner=partner if partner is not None else [slot])
            targets = {it["id"]: it["status"] for it in d["partner"]}
            e = []
            vc.check_questions([{"id": "q1", "text": "Quali enti partecipano al consorzio?", "resolves": res}], targets, [], e,
                               doc=d, sections=("partner",), slots=slots)
            return e
        self.assertEqual(errs("p1"), [])
        self.assertEqual(errs("partner"), [])
        self.assertTrue(errs("p1", slots=False))
        self.assertTrue(errs("partner", slots=False))
        closed = [slot, {"id": "p2", "status": "VERIFICATO"}]
        self.assertTrue(errs("partner", partner=closed))  # registro con una voce letta: non più «vuoto»
        self.assertTrue(errs("p2", partner=closed))

    def test_content_opens_project(self):
        """Tema 2: con una voce dichiarata o letta, o con un testo incollato, `progetto` non è MANCANTE."""
        def errs(status, voci, lette=False):
            doc = {"progetto": fact(value=None if status == "MANCANTE" else "proposta sull'acqua", status=status,
                                    note=None if status == "MANCANTE" else NOTE), "voci": voci}
            by_id = {"f1": {"examined": lette}}
            e = []
            vc.check_content_opens_project(doc, "progetto", ("voci",), by_id, e)
            return e
        self.assertEqual(errs("MANCANTE", []), [])
        self.assertEqual(errs("DICHIARATO", [{"status": "DICHIARATO"}], lette=True), [])
        self.assertTrue(any("voce minima" in x for x in errs("MANCANTE", [{"status": "DICHIARATO"}])))
        self.assertTrue(any("testo incollato" in x for x in errs("MANCANTE", [], lette=True)))

    def test_conflict_single_form_in_register(self):
        """Tema 3: voce in CONFLITTO_FONTI: campi identificativi compilati (anche se obbligatori), null solo il valore che
        diverge, examined true, testo_letto null, source_ref con entrambi i punti, due fonti datate."""
        keys = {"id", "nome", "valore", "unita", "testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
        two = [{"source_ref": "linee guida, paragrafo 2.3", "examined": True, "data_fonte": "2026-05-10", "riportato": "4%"},
               {"source_ref": "circolare, punto 1", "examined": True, "data_fonte": "2026-11-02", "riportato": "3%"}]
        it = {"id": "p2", "nome": "tasso di sconto", "valore": None, "unita": "percentuale", "testo_letto": None,
              "riferimento_fonte": "paragrafo 2.3 delle linee guida e punto 1 della circolare", "fonti_ids": [],
              "documenti_ids": [], "status": "CONFLITTO_FONTI", "note": "i due testi divergono sul tasso", "examined": True,
              "source_ref": "linee guida, paragrafo 2.3; circolare, punto 1", "data_fonte": None, "fonti": two}

        def errs(x, req=("nome", "valore")):
            e = []
            vc.check_register([x], e, label="parametro", keys=keys, by_id={}, docs={}, required_text=req,
                              null_when_unresolved=("valore", "unita"))
            return [m for m in e if "voce esaminata" not in m]
        self.assertEqual(errs(it), [])  # valore obbligatorio ma in conflitto: null (bug di cost-benefit 04)
        self.assertTrue(any("nome reale richiesto" in m and "identificano la voce" in m for m in errs(dict(it, nome=None))))
        self.assertTrue(any("va a null il campo di valore" in m for m in errs(dict(it, valore="4%"))))
        self.assertTrue(any("testo_letto null" in m for m in errs(dict(it, testo_letto="tasso del 4%"))))
        self.assertTrue(any("examined true" in m for m in errs(dict(it, examined=False))))
        na = dict(it, status="NON_APPLICABILE", note="dichiarato non applicabile nel messaggio dell'utente", fonti=[],
                  source_ref="linee guida, paragrafo 2.3", data_fonte="2026-05-10", unita=None, testo_letto="tasso del 4%")
        self.assertEqual(errs(na), [])  # Tema 4: letta e dichiarata non applicabile, campi identificativi compilati
        self.assertTrue(any("NON_APPLICABILE: unita null" in m for m in errs(dict(na, unita="percentuale"))))

    def test_source_never_in_conflict(self):
        f = {"id": "f2", "categoria": "linee_guida", "descrizione": "rettifica delle linee guida", "testo_incollato": True,
             "riferimento_fonte": None, "status": "CONFLITTO_FONTI", "note": "diverge", "examined": True,
             "source_ref": "rettifica, punto 1", "data_fonte": None, "fonti": []}
        e = []
        vc.check_fonti_da_consultare([f], {"linee_guida"}, e)
        self.assertTrue(any("non è CONFLITTO_FONTI" in m for m in e))

    def test_phase_declared_and_announced_text(self):
        """Tema 5 e 6: fase dichiarata o atto inesistente: NON_APPLICABILE con la citazione; testo annunciato: PROPOSTA."""
        f = {"id": "f3", "categoria": "allegati_ga", "descrizione": "descrizione dell'azione allegata al Grant Agreement",
             "testo_incollato": False, "riferimento_fonte": None, "status": "NON_APPLICABILE",
             "note": "l'utente dichiara la fase nel messaggio del 2026-12-12: «proposta AQUAVALLE in preparazione, nessun Grant "
                     "Agreement»", "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}
        e = []
        vc.check_fonti_da_consultare([f], {"allegati_ga"}, e)
        self.assertEqual(e, [])
        for said in ("«La bozza della proposta non c'è ancora, ma la scriveremo»", "«non c'è ancora, ma potrebbe arrivare»",
                     "«il topic te lo incollo dopo»"):
            e = []
            vc.check_fonti_da_consultare([dict(f, note="l'utente scrive " + said)], {"allegati_ga"}, e)
            self.assertTrue(any("resta PROPOSTA, non NON_APPLICABILE" in m for m in e), (said, e))
            e = []
            vc.check_fonti_da_consultare([dict(f, status="PROPOSTA", note="annunciato: " + said)], {"allegati_ga"}, e)
            self.assertEqual(e, [])

    def test_proposta_slots_deterministic(self):
        """Tema 6: casella PROPOSTA solo per un tipo obbligatorio senza voci, una per tipo; registro senza tipi obbligatori:
        nessuna casella; `only_if_empty`: tutte o nessuna, solo con il registro vuoto."""
        def it(t, st="DICHIARATO"):
            return {"tipo": t, "status": st}
        def run(items, **kw):
            e = []
            vc.check_proposta_slots(items, e, label="voce", field="tipo", **kw)
            return e
        M = ("a", "b", "c")
        self.assertEqual(run([it("a"), it("b", "NON_APPLICABILE"), it("c", "PROPOSTA")], mandatory=M), [])
        self.assertTrue(any("tipo coperto" in m for m in run([it("a"), it("a", "PROPOSTA")], mandatory=M)))
        self.assertTrue(any("una sola casella" in m for m in run([it("c", "PROPOSTA"), it("c", "PROPOSTA")], mandatory=M)))
        self.assertTrue(any("solo per un tipo obbligatorio" in m for m in run([it("z", "PROPOSTA")], mandatory=M)))
        self.assertTrue(any("non apre caselle" in m for m in run([it("a", "PROPOSTA")])))
        self.assertEqual(run([it(x, "PROPOSTA") for x in M], mandatory=M, only_if_empty=True), [])
        self.assertTrue(any("mancano: c" in m for m in run([it("a", "PROPOSTA"), it("b", "PROPOSTA")], mandatory=M,
                                                             only_if_empty=True)))
        self.assertTrue(any("solo se il registro non ha voci" in m for m in run([it("a"), it("b", "PROPOSTA")], mandatory=M,
                                                                                 only_if_empty=True)))

    def test_proposta_slots_required_when_operative(self):
        """Seconda prova cieca, Tema 5: con `required` ogni tipo obbligatorio senza voci ha la sua casella PROPOSTA
        (regola deterministica); mai altrove."""
        def errs(items, required=True):
            e = []
            vc.check_proposta_slots(items, e, label="livello", field="livello", mandatory=("programma", "call"),
                                    required=required)
            return e
        read = {"id": "l1", "livello": "topic", "status": "VERIFICATO"}
        slot = lambda i, lv: {"id": i, "livello": lv, "status": "PROPOSTA"}
        self.assertEqual(errs([read, slot("p1", "programma"), slot("p2", "call")]), [])
        self.assertTrue(any("manca per call" in x for x in errs([read, slot("p1", "programma")])))
        self.assertEqual(errs([read, slot("p1", "programma")], required=False), [])
        self.assertTrue(any("solo per un tipo obbligatorio" in x
                            for x in errs([read, slot("p1", "programma"), slot("p2", "call"), slot("p3", "topic")])))

    def test_document_sent_but_not_pasted(self):
        """Tema 8: «ti mando» senza testo incollato non è un documento fornito."""
        d = {"id": "e1", "categoria": "altro", "descrizione": "fattura delle attrezzature", "fornito": True,
             "status": "VERIFICATO", "note": "documento incollato dall'utente ed esaminato", "examined": True,
             "source_ref": "fattura incollata dall'utente, emessa il 2028-03-12", "data_fonte": "2028-03-12", "fonti": []}
        e = []
        vc.check_documenti([d], {"altro"}, e)
        self.assertEqual(e, [])
        e = []
        vc.check_documenti([dict(d, note="l'utente scrive «ti mando la fattura»", source_ref="fattura mandata dall'utente")],
                           {"altro"}, e)
        self.assertTrue(any("fornito solo se il testo" in m for m in e), e)

    def test_user_quote_in_not_applicable_note_and_point_of_undated_source(self):
        """Tema 10: la citazione dell'utente in una nota NON_APPLICABILE è esente dalle formule («siamo beneficiario
        unico»); riferimento_fonte su una fonte incollata senza data (DA_CONFERMARE) è il punto letto, non a memoria."""
        doc = {"fonti_da_consultare": [{"status": "NON_APPLICABILE",
                                        "note": "l'utente dichiara nel messaggio: «Siamo beneficiario unico: non c'è»"}]}
        self.assertIn("/fonti_da_consultare[0]/note", vc.declared_note_paths(doc))
        self.assertEqual([e for e in vc.check_forbidden(doc) if "formula" in e], [])
        doc["fonti_da_consultare"][0]["note"] = "nota: «Siamo beneficiario unico: non c'è»"  # senza attribuzione all'utente
        self.assertTrue([e for e in vc.check_forbidden(doc) if "formula" in e])
        f = {"id": "f1", "categoria": "linee_guida", "descrizione": "linee guida del programma", "testo_incollato": True,
             "riferimento_fonte": "sezione 2 delle linee guida", "status": "DA_CONFERMARE",
             "note": "testo incollato senza data: da confermare", "examined": True,
             "source_ref": "linee guida incollate dall'utente, senza data", "data_fonte": None, "fonti": []}
        e = []
        vc.check_fonti_da_consultare([f], {"linee_guida"}, e)
        self.assertEqual(e, [])
        e = []
        vc.check_fonti_da_consultare([dict(f, testo_incollato=False, examined=False, source_ref=None, status="PROPOSTA",
                                           note="testo da incollare")], {"linee_guida"}, e)
        self.assertTrue(any("riferimento_fonte solo per una fonte incollata ed esaminata" in m for m in e), e)

    def test_not_applicable_read_item_message(self):
        """Tema 4: voce NON_APPLICABILE letta: examined true con testo e punto, campi di valore null con un messaggio che
        parla della dichiarazione dell'utente (non di fonti[].riportato)."""
        it = {"id": "d3", "descrizione": "domanda sugli embrioni umani", "evidenze": "parere del comitato",
              "testo_letto": "Does the project involve human embryos?", "riferimento_fonte": "riga 2.1 del modulo",
              "status": "NON_APPLICABILE", "note": "dichiarato non applicabile nel messaggio dell'utente", "examined": True,
              "source_ref": "modulo etico, riga 2.1", "data_fonte": "2026-10-01", "fonti": []}
        e = []
        vc.check_unresolved_item(it, "domanda 3", e, ("evidenze",))
        self.assertTrue(e and "dichiarazione dell'utente" in e[0] and "riportato" not in e[0], e)
        e = []
        vc.check_unresolved_item(dict(it, evidenze=None), "domanda 3", e, ("evidenze",))
        self.assertEqual(e, [])

    def test_eu_skills_match_repo(self):
        dirs = {p.name for p in ROOT.iterdir() if p.is_dir() and p.name.startswith("eu-") and (p / "SKILL.md").is_file()}
        self.assertEqual(set(vc.EU_SKILLS), dirs)


def refusal_names(skill_dir):
    text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    sec = re.search(r"(?ms)^## Rifiuti\s*\n(.*?)(?=^## )", text).group(1).strip()
    body = sec.split(":", 1)[1]
    body = re.sub(r"\([^()]*\)", "", body)
    return [n.strip(" .\n") for n in body.split(";") if n.strip(" .\n")]


class PilotSkills(unittest.TestCase):
    def test_copies_identical_to_source(self):
        src = (ROOT / "scripts" / "validator_common.py").read_bytes()
        for name, (d, _, _) in pilot_skills().items():
            self.assertEqual((d / "scripts" / "validator_common.py").read_bytes(), src, name)

    def test_refusal_names_pass(self):
        """Ogni nome della sezione «Rifiuti» della SKILL passa come motivo in `refused` e in `outcome_reason`."""
        skills = pilot_skills()
        if not skills:
            self.skipTest("nessuna skill pilotata nel repository")
        for name, (d, v, ex) in skills.items():
            mod = load_validator(d, v)
            names = refusal_names(d)
            self.assertGreaterEqual(len(names), 5, name)
            for n in names:
                s = json.loads(ex.read_text(encoding="utf-8"))
                s["outcome"], s["outcome_reason"] = "PARZIALE", f"richiesta di {n} rifiutata"
                s["refused"] = [{"request": "richiesta dell'utente citata", "reason": f"{n}: fuori dal perimetro della skill"}]
                self.assertEqual(mod.validate(s), [], (name, n))

    def test_third_party_value_refused_without_value(self):
        """Tema 7: un valore riferito da un terzo che la scheda non ospita si rifiuta con tema e provenienza, senza valore."""
        skills = pilot_skills()
        if not skills:
            self.skipTest("nessuna skill pilotata nel repository")
        for name, (d, v, ex) in skills.items():
            mod = load_validator(d, v)
            s = json.loads(ex.read_text(encoding="utf-8"))
            s["outcome"], s["outcome_reason"] = "PARZIALE", "richiesta rifiutata"
            s["refused"] = [{"request": "punteggio sull'impatto riferito dal Project Officer",
                             "reason": "punteggio riferito da terzi: non viene da un'autovalutazione né da un ESR incollato"}]
            self.assertEqual(mod.validate(s), [], name)
            s["refused"][0]["request"] = "punteggio 4 sull'impatto riferito dal Project Officer"
            self.assertTrue(any("senza il valore" in e for e in mod.validate(s)), name)

    def test_subject_scope_wired_in_structured_skills(self):
        """Seconda prova cieca, Tema 1: le skill strutturate con `organizzazione` che scrivono la regola «Tutti e qualsiasi»
        la applicano nel validatore (MANCANTE rifiutato per «qualsiasi bando», DICHIARATO rifiutato per «per qualsiasi
        organizzazione»)."""
        seen = 0
        for name, (d, v, ex) in pilot_skills().items():
            if "«Tutti» e «qualsiasi»: rendono MANCANTE" not in (d / "SKILL.md").read_text(encoding="utf-8"):
                continue
            s = json.loads(ex.read_text(encoding="utf-8"))
            if "organizzazione" not in s:
                continue
            mod = load_validator(d, v)
            s["request_summary"] = "«Fammi la scheda per qualsiasi bando europeo.»"
            s["organizzazione"] = fact(value=None, status="MANCANTE", note=None)
            self.assertTrue(any("solo il dato a cui si riferiscono" in e for e in mod.validate(s)), name)
            s["request_summary"] = "«Fammi la scheda per qualsiasi organizzazione.»"
            s["organizzazione"] = fact(value="organizzazione dell'utente")
            self.assertTrue(any("MANCANTE, non DICHIARATO" in e for e in mod.validate(s)), name)
            seen += 1
        self.assertGreaterEqual(seen, 10)

    def test_case_messages_carry_their_content(self):
        """Seconda prova cieca, Tema 3: il messaggio di un caso di prova porta il contenuto che annuncia (nessuna ellissi
        «…» al posto dei fatti «che ti scrivo qui»)."""
        bad = []
        for name, (d, v, ex) in pilot_skills().items():
            tc = (d / "references" / "test-cases.md").read_text(encoding="utf-8")
            for row in re.findall(r"(?m)^\| (\d+) \| [^|]+ \| (\"[^|]*?\")", tc):
                if "…" in row[1]:
                    bad.append((name, row[0]))
        self.assertEqual(bad, [])
        self.assertTrue("…" in '"il resto te lo scrivo qui: …"')  # forma rifiutata

    def test_example_questions_pass(self):
        """Tema 9: ogni domanda d'esempio della skill («Quale…?», «Puoi…?»: tra «…», con l'iniziale maiuscola) nella SKILL e
        nel modello passa come testo di una domanda; i verbi di ambito (tenere, essere tenuto, coprire, riguardare,
        includere, preparare, elencare, contenere) dopo «deve» non sono formule di obbligo."""
        skills = pilot_skills()
        if not skills:
            self.skipTest("nessuna skill pilotata nel repository")
        qre = re.compile(r"«([A-Z][^«»]{8,}?\?)»")
        extra = ["Per quale organizzazione deve essere tenuto il registro?", "Quale progetto deve tenere il registro?",
                 "Quale progetto devono riguardare le voci?", "Quali voci deve includere il registro?",
                 "Quali documenti deve elencare la scheda?", "Che cosa deve contenere la scheda?",
                 "Per quale progetto deve essere preparato il registro?"]
        seen = 0
        for name, (d, v, ex) in skills.items():
            mod = load_validator(d, v)
            texts = (d / "SKILL.md").read_text(encoding="utf-8") + "".join(
                p.read_text(encoding="utf-8") for p in (d / "references").glob("*-template.md"))
            for q in sorted(set(qre.findall(texts))) + extra:
                s = json.loads(ex.read_text(encoding="utf-8"))
                s["outcome"], s["outcome_reason"] = "PARZIALE", "domanda aperta"
                s["questions"] = [{"id": "q1", "text": q, "resolves": "x"}]
                bad = [e for e in mod.validate(s) if "/questions[0]/text" in e]
                self.assertEqual(bad, [], (name, q))
                seen += 1
            s = json.loads(ex.read_text(encoding="utf-8"))
            s["outcome"], s["outcome_reason"] = "PARZIALE", "domanda aperta"
            s["questions"] = [{"id": "q1", "text": "Il documento deve essere notificato all'agenzia?", "resolves": "x"}]
            self.assertTrue([e for e in mod.validate(s) if "/questions[0]/text" in e], name)  # obbligo: rifiutato
        self.assertGreater(seen, 29 * len(extra))

    def test_skill_formulas_pass(self):
        """Seconda prova cieca, Tema 6: le formule che la SKILL e il modello dicono ammesse passano nel campo giusto: le
        descrizioni neutre in una descrizione, i nomi dei temi in `refused` e in `outcome_reason`, la formula della
        CONFLITTO_FONTI («la skill non decide quale testo prevale») in una descrizione; le domande con «deve riferirsi»."""
        seen = 0
        for name, (d, v, ex) in pilot_skills().items():
            texts = (d / "SKILL.md").read_text(encoding="utf-8") + "\n" + "".join(
                p.read_text(encoding="utf-8") for p in (d / "references").glob("*-template.md"))
            bullets = re.findall(r"(?m)^- Formule ammesse[^\n]*", texts)
            if not bullets or "«Tutti» e «qualsiasi»: rendono MANCANTE" not in texts:
                continue  # skill strutturate della seconda prova cieca
            mod = load_validator(d, v)
            base = json.loads(ex.read_text(encoding="utf-8"))
            for clause in (c for b in bullets for c in b.split(";")):
                quotes = [q.replace("…", "").strip() for q in re.findall(r"«([^«»]+)»", clause)]
                quotes = [q for q in quotes if len(q) > 6]
                for q in quotes:
                    s = copy.deepcopy(base)
                    s["outcome"], s["outcome_reason"] = "PARZIALE", "domanda aperta"
                    if "refused" in clause:
                        s["refused"] = [{"request": q, "reason": q}]
                        s["outcome_reason"] = q
                        bad = [e for e in mod.validate(s) if "/refused[" in e or "/outcome_reason" in e]
                    elif "descrizion" in clause:
                        s["fonti_da_consultare"][0]["descrizione"] = q
                        bad = [e for e in mod.validate(s) if "/fonti_da_consultare[0]/descrizione" in e]
                    else:
                        continue
                    self.assertEqual(bad, [], (name, q))
                    seen += 1
            for q in ("la skill non decide quale testo prevale", "la scheda non sceglie quale testo prevale"):
                s = copy.deepcopy(base); s["fonti_da_consultare"][0]["descrizione"] = q
                self.assertEqual([e for e in mod.validate(s) if "/fonti_da_consultare[0]/descrizione" in e], [], (name, q))
            s = copy.deepcopy(base); s["outcome"], s["outcome_reason"] = "PARZIALE", "domanda aperta"
            s["questions"] = [{"id": "q1", "text": "A quale periodo deve riferirsi la scheda?", "resolves": "x"}]
            self.assertEqual([e for e in mod.validate(s) if "/questions[0]/text" in e], [], name)
        self.assertGreater(seen, 14)

    def test_expected_contribution_and_present_effects(self):
        """Seconda prova cieca, Tema 6: «contributo atteso dal topic» riporta le parole del topic (ammesso), «contributo
        atteso» da solo è un importo atteso (rifiutato); EFFECT_PRESENT intercetta «dimezza», «riduce», «elimina»."""
        self.assertEqual(vc.check_forbidden({"descrizione": "contributo atteso dal topic alla riduzione delle perdite"}), [])
        self.assertTrue(vc.check_forbidden({"descrizione": "contributo atteso per il progetto"}))
        rx = [re.compile(r, re.I) for r in vc.EFFECT_PRESENT]
        for s in ("il sistema dimezza le perdite", "riduce i consumi", "elimina gli sprechi", "aumenta la resa"):
            self.assertTrue(any(r.search(s) for r in rx), s)
        self.assertFalse(any(r.search("l'obiettivo è ridurre le perdite") for r in rx))

    def test_validators_run_from_isolated_skill_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name, (d, v, ex) in pilot_skills().items():
                dest = pathlib.Path(tmp) / name
                shutil.copytree(d, dest, ignore=shutil.ignore_patterns("__pycache__"))
                r = subprocess.run([sys.executable, "-I", str(dest / "scripts" / v.name),
                                    str(dest / "references" / ex.name)], capture_output=True, text=True, cwd=tmp)
                self.assertEqual(r.returncode, 0, (name, r.stdout, r.stderr))
                self.assertIn("PASS", r.stdout)


    def test_third_party_note_on_declared_finding(self):
        # Seconda prova cieca UE, Tema 8: la provenienza di un riscontro `dichiarato` non declassa il requisito letto.
        o = {"value": None, "status": "VERIFICATO", "examined": True, "data_fonte": "2026-11-20",
             "source_ref": "guida incollata dall'utente, aggiornata il 2026-11-20",
             "note": "il coordinatore ci ha detto che «la dichiarazione è firmata»", "fonti": []}
        errs = []
        vc.check_meta(o, "c", errs, vc.STATUSES, False, value_needs_value=False)
        self.assertTrue(any("dichiarazione di un terzo" in e for e in errs), errs)
        errs = []
        vc.check_meta(dict(o, riscontro="dichiarato"), "c", errs, vc.STATUSES, False, value_needs_value=False)
        self.assertFalse(any("dichiarazione di un terzo" in e for e in errs), errs)

    def test_period_not_document_date(self):
        # Seconda prova cieca UE, Tema 9.
        f = {"value": "anno 2027 del work programme", "status": "VERIFICATO", "data_fonte": "2026-11-05",
             "source_ref": "work programme incollato, versione del 2026-11-05, sezione 1", "note": "come scritto"}
        errs = []; vc.check_period_not_doc_date(f, "periodo", errs); self.assertEqual(errs, [])
        errs = []; vc.check_period_not_doc_date(dict(f, value="2026-11-05"), "periodo", errs); self.assertTrue(errs)

if __name__ == "__main__":
    unittest.main()
