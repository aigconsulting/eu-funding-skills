#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-work-package-designer (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_work_package_designer.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto, organizzazione), il registro di work package, task, deliverable e milestone SOLO come dichiarati dall'utente o
letti in un testo incollato ed esaminato (call o topic, proposta, descrizione dell'azione allegata al Grant Agreement):
codice, titolo, work package di appartenenza, partner responsabile, periodo in mesi di progetto, person-month e mezzo di
verifica come detti o scritti (numeri nel testo letto o nella citazione «…» dell'utente), periodi mai convertiti in date,
caselle PROPOSTA della skill senza contenuto, collegamenti fra elementi, documenti, fonti da consultare per categoria,
domande, rinvii e rifiuti, l'esito determinato dalle regole e, in modo euristico, l'assenza di date calcolate, di
person-month o budget allocati dalla skill, di cammini critici e giudizi. NON verifica la coerenza del piano di lavoro
e NON verifica che i testi dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-work-package-designer"
FATTI = ("progetto", "organizzazione")
ESSENZIALI = ("progetto", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
TIPI = {"work_package", "task", "deliverable", "milestone"}
DOC_CATEGORIE = {"piano_di_lavoro_interno", "cronoprogramma", "documento_interno", "altro"}
FONTI = {"call_o_topic", "proposta", "allegati_ga"}
LISTS = ("elementi", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
CONTENT = ("codice", "titolo", "wp", "partner", "periodo", "mesi_persona", "mezzo_di_verifica")
ITEM_KEYS = {"id", "tipo", "collegata_a", "testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | set(CONTENT) | vc.META
EXTRA_KEY_PARTS = ("budget", "costo", "costi", "importo", "cammino", "data_inizio", "data_fine", "data_consegna",
                   "durata_calcolat", "effort_stimat", "ritardo", "capacita", "carico")
WP_PLAN = [
    r"\bcammino\s+critico\b|\bpercorso\s+critico\b",
    r"\b(?:in\s+totale|complessivament\w+|totale\s+(?:di|dei|del))\b[^.;]{0,30}\b(?:mesi[\s-]persona|person[\s-]?month\w*|pm)\b",
    r"\b(?:durata|effort|impegno|mesi[\s-]persona|person[\s-]?month\w*)\s+(?:stimat|calcolat|ricavat|suggerit|propost|"
    r"ragionevol|congru)\w*",
    r"\b(?:ritardo|ritardi)\s+(?:previst|probabil|stimat|attes)\w*|\b(?:è|sono|risulta|risultano)\s+in\s+ritardo\b",
    r"\b(?:sovraccaric\w+|sottodimensionat\w+|sovradimensionat\w+)\b|\bcapacità\s+(?:\w+\s+)?(?:insufficient|"
    r"sufficient|adeguat|inadeguat)\w*",
]
EXTRA_MERIT = WP_PLAN + vc.QUALITY_JUDGEMENT + vc.TIME_FORECAST + vc.PROMISE
CONTENT_PATH_RE = re.compile(r"^/elementi\[\d+\]/(?:" + "|".join(CONTENT) + r")$")
# Periodo con una data (anno, mese dell'anno, giorno): solo come scritto nel testo letto o detto dall'utente.
CALENDAR_RE = re.compile(r"\b(?:19|20)\d{2}\b|\b(?:" + "|".join(vc.MESI) + r")\b|\d{1,2}/\d{1,2}/\d{2,4}", re.I)


def lenient(path):
    """Valori dei fatti e contenuti degli elementi come detti o letti (i numeri li controlla check_as_said/as_written)."""
    return vc.is_value_path(path) or CONTENT_PATH_RE.match(path) is not None


def check_period(it, lab, errs):
    """I mesi di progetto restano come dichiarati o scritti («M1-M12»): una data di calendario nel periodo compare tale e
    quale nel testo letto o nella citazione dell'utente (la skill non converte i mesi di progetto in date)."""
    p = it.get("periodo")
    if not isinstance(p, str) or not CALENDAR_RE.search(p):
        return
    note = it.get("note") if isinstance(it.get("note"), str) else ""
    sources = [it.get("testo_letto") or ""] if it.get("examined") is True else vc.QUOTE_RE.findall(note)
    if not any(p.casefold() in s.casefold() for s in sources):
        errs.append(f"{lab}: periodo con una data di calendario non scritta così nel testo letto né nella citazione "
                    "dell'utente: i mesi di progetto restano come dichiarati («M1-M12»), mai convertiti in date")


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, merit=vc.MERIT_DESIGN, lenient=lenient)
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.EU_SKILLS if skills is None else set(skills)) - {SELF}
    for k in FATTI:
        if not vc.check_fact(doc[k], k, errs):
            return errs
    st = {k: doc[k].get("status") for k in FATTI}
    by_id = vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)
    docs = vc.doc_index(doc["documenti"])

    open_items, targets, index = vc.check_register(
        doc["elementi"], errs, label="elemento", keys=ITEM_KEYS, by_id=by_id, docs=docs, enums={"tipo": TIPI},
        required_text=(), optional_text=CONTENT, as_written=CONTENT,
        as_said=CONTENT, null_when_unresolved=("periodo", "mesi_persona", "partner", "mezzo_di_verifica"),
        closed=("VERIFICATO", "DICHIARATO", "NON_APPLICABILE"), proposta=CONTENT)
    vc.check_title_or_code(doc["elementi"], "elemento", errs)
    vc.check_links(doc["elementi"], index, "elemento", errs)
    for i, it in enumerate(doc["elementi"], 1):
        if isinstance(it, dict):
            check_period(it, f"elemento {i}", errs)
            if it.get("tipo") != "milestone" and it.get("mezzo_di_verifica") is not None:
                errs.append(f"elemento {i}: mezzo_di_verifica solo per una milestone")
            check_wp_named(it, f"elemento {i}", errs)
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("elementi",))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id, registers=("elementi",),
                     open_items=open_items,
                     open_reason="caselle PROPOSTA da compilare, elementi da confermare, non verificabili o in conflitto",
                     ask_text=False, extra_blockers=() if doc["elementi"] else ("nessun elemento del piano di lavoro",))
    return errs


def check_wp_named(it, lab, errs):
    """Tema 11: il `wp` di un task, deliverable o milestone si registra solo se il testo letto o la citazione dell'utente
    nomina il work package («WP2», «work package 2»); non si ricava dalla numerazione («T2.1», «D2.1») né dalla posizione
    nella tabella. Il collegamento in `collegata_a` resta una forma proposta dalla skill."""
    wp = it.get("wp")
    if it.get("tipo") == "work_package" or not isinstance(wp, str) or not wp.strip():
        return
    digits = re.findall(r"\d+", wp)
    if not digits:
        return
    n = digits[0]
    said = " ".join(x for x in (it.get("testo_letto"), it.get("note")) if isinstance(x, str))
    if it.get("status") == "CONFLITTO_FONTI":
        said += " " + " ".join(f.get("riportato") or "" for f in it.get("fonti") or [] if isinstance(f, dict))
    if not re.search(r"\b(?:WP|work\s*package)\s*0*" + n + r"\b", said, re.I):
        errs.append(f"{lab}: wp '{wp}' non è nominato nel testo letto né nella citazione dell'utente: il work package di "
                    "appartenenza non si ricava dalla numerazione del task o del deliverable (wp null; il collegamento in "
                    "collegata_a resta una forma proposta)")


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_work_package_designer.py", validate))
