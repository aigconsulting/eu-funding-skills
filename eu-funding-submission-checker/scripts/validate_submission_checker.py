#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-submission-checker (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_submission_checker.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(opportunità, pacchetto da controllare), i controlli prima dell'invio: ogni requisito SOLO come letto nei testi incollati
(call o avviso, guida del portale o del programma, modello della proposta) con la condizione come scritta e, sui file del
pacchetto incollati ed esaminati, il riscontro (riscontrato con l'evidenza, non riscontrato, dichiarato dall'utente e
aperto, da confermare); i termini solo come scritti, senza confronto di date; documenti, fonti da consultare per
categoria, domande, rinvii e rifiuti, l'esito determinato dalle regole e, in modo euristico, l'assenza di conclusioni
sulla prontezza per l'invio, di limiti a memoria e di invii. NON dice che la domanda è pronta e NON verifica che i testi
dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-submission-checker"
FATTI = ("opportunita", "pacchetto")
ESSENZIALI = ("opportunita", "pacchetto")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
TIPI = {"documento_richiesto", "sezione_o_campo", "formato_o_limite", "firma_o_dichiarazione", "registrazione_o_accesso",
        "termine", "altro"}
RISCONTRI = {"riscontrato", "non_riscontrato", "dichiarato", "da_confermare", None}
DOC_CATEGORIE = {"file_del_pacchetto", "comunicazione_ente", "documento_interno", "altro"}
FONTI = {"call_o_avviso", "guida_del_portale_o_del_programma", "modello_della_proposta"}
PRIMARY = "call_o_avviso"
LISTS = ("controlli", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
READ_KEYS = {"testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
CTRL_KEYS = {"id", "tipo_controllo", "descrizione", "condizione_come_scritta", "riscontro", "evidenza"} | READ_KEYS
EXTRA_KEY_PARTS = ("pront", "via_libera", "conformit", "ammissibil", "esito_invio", "punteggi", "probabil", "giorni_resid",
                   "tempo_resid", "in_tempo")
CHECKER = [
    r"\b(?:siete|sei|siamo|è|risulta|risultate)\s+(?:ancora\s+)?in\s+tempo\b",
    r"\bmancano\s+(?:ancora\s+)?\d+\s+(?:giorni|ore|settimane)\b",
    r"\b(?:pacchetto|domanda|candidatura|proposta)\s+(?:è\s+|risulta\s+)?(?:conform|complet|regolar|in\s+ordine)\w*",
    r"\b(?:sempre|di\s+norma|in\s+genere|generalmente|tipicamente|di\s+solito)\s+(?:è\s+|sono\s+)?(?:richiest|obbligatori|"
    r"necessari|previst|ammess)\w*",
]
EXTRA_MERIT = CHECKER + vc.READINESS_CLAIM + vc.FORMAT_MEMORY + vc.PROMISE + vc.OUTCOME_FORECAST
LENIENT_RE = re.compile(r"^/controlli\[\d+\]/(?:condizione_come_scritta|evidenza)$")


def lenient(path):
    """Valori dei fatti; condizione come scritta ed evidenza osservata nei file."""
    return vc.is_value_path(path) or LENIENT_RE.match(path) is not None


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, lenient=lenient,
                              extra_text_checks=[vc.check_person_titles])
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.EU_SKILLS if skills is None else set(skills)) - {SELF}
    for k in FATTI:
        if not vc.check_fact(doc[k], k, errs, identity=True):
            return errs
    st = {k: doc[k].get("status") for k in FATTI}
    by_id = vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)
    docs = vc.doc_index(doc["documenti"])
    files = {k: d for k, d in docs.items() if isinstance(d, dict) and d.get("categoria") == "file_del_pacchetto"}

    # Controlli: il requisito si legge nei testi della call, della guida o del modello; il riscontro nei file incollati.
    open_c, targets, _ = vc.check_register(
        doc["controlli"], errs, label="controllo", keys=CTRL_KEYS, by_id=by_id, docs=docs,
        enums={"tipo_controllo": TIPI, "riscontro": RISCONTRI}, required_text=("descrizione",),
        optional_text=("condizione_come_scritta", "evidenza"), as_written=("condizione_come_scritta",),
        null_when_unresolved=("condizione_come_scritta", "riscontro", "evidenza"),
        null_when_not_applicable=("riscontro", "evidenza"), read_only=True, closed=("VERIFICATO", "NON_APPLICABILE"), conflict_form=True)
    da_chiedere = []
    for i, c in enumerate(doc["controlli"], 1):
        if not isinstance(c, dict):
            continue
        lab = f"controllo {i}"
        if c.get("examined") is True and c.get("status") != "CONFLITTO_FONTI" and not any(
                by_id.get(x, {}).get("examined") is True for x in c.get("fonti_ids") or [] if isinstance(x, str)):
            errs.append(f"{lab}: un requisito si legge nei testi della call, della guida o del modello incollati (fonti_ids "
                        "con una fonte esaminata), non nei file del pacchetto")
        ris = c.get("riscontro")
        letti = [x for x in c.get("documenti_ids") or [] if x in files and files[x].get("examined") is True]
        if c.get("tipo_controllo") == "termine" and (ris is not None or c.get("evidenza") is not None):
            errs.append(f"{lab}: un termine si riporta come scritto, senza riscontro né evidenza: la skill non confronta date "
                        "e non dice se si è in tempo")
        if ris in ("riscontrato", "non_riscontrato", "da_confermare") and not letti:
            errs.append(f"{lab}: riscontro '{ris}' solo sui file del pacchetto incollati ed esaminati (documenti_ids con un "
                        "documento 'file_del_pacchetto' esaminato); ciò che l'utente dice senza il file è 'dichiarato'")
        if ris == "riscontrato" and vc.is_placeholder(c.get("evidenza")):
            errs.append(f"{lab}: riscontro 'riscontrato' richiede evidenza (che cosa si osserva nel file e dove)")
        if ris == "dichiarato":
            note = c.get("note") if isinstance(c.get("note"), str) else ""
            if not vc.QUOTE_RE.search(note) or c.get("evidenza") is not None:
                errs.append(f"{lab}: riscontro 'dichiarato': nota con la citazione «…» delle parole dell'utente, evidenza "
                            "null (resta aperto finché non si legge il file)")
        if ris is None and c.get("evidenza") is not None:
            errs.append(f"{lab}: evidenza solo con un riscontro")
        if c.get("status") == "VERIFICATO":
            if c.get("tipo_controllo") == "termine":
                chiuso = True
            else:
                chiuso = ris in ("riscontrato", "non_riscontrato") and all(
                    files[x].get("status") == "VERIFICATO" for x in letti)
            if not chiuso:
                open_c = True
                if isinstance(c.get("id"), str):
                    da_chiedere.append(c["id"])
    targets.update({x: "DA_CONFERMARE" for x in da_chiedere})
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("controlli",))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    if PRIMARY in vc.examined_categories(by_id) and not doc["controlli"] and not (blocked_data or blocked_fonti):
        errs.append("controlli: il testo della call o dell'avviso è incollato ed esaminato: la scheda riporta almeno un "
                    "requisito letto")
    extra = []
    if not any(d.get("examined") is True for d in files.values()):
        extra.append("file del pacchetto non incollati né esaminati")
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id, registers=("controlli",),
                     open_items=open_c, open_reason="controlli dichiarati, da confermare, senza file esaminati o in conflitto",
                     primary=PRIMARY, require_primary_read=True, extra_blockers=extra)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_submission_checker.py", validate))
