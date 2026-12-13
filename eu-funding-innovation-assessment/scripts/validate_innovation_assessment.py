#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-innovation-assessment (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_innovation_assessment.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto, organizzazione), lo stato dell'arte come registro di riferimenti (pubblicazioni, brevetti, progetti, prodotti)
dichiarati dall'utente o letti nei testi incollati, con la differenza solo come dichiarata o letta, le definizioni di TRL
SOLO lette nel testo incollato (mai a memoria), il TRL di partenza e di arrivo SOLO come dichiarati o letti, collegati
alla definizione letta con lo stesso livello, le caselle PROPOSTA senza contenuto, documenti, fonti da consultare per
categoria, domande, rinvii e rifiuti, l'esito determinato dalle regole e, in modo euristico, l'assenza di giudizi di
novità, di avanzamento oltre lo stato dell'arte e di TRL dati per raggiunti. NON valuta l'innovazione e NON verifica che
i testi dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-innovation-assessment"
FATTI = ("progetto", "organizzazione")
ESSENZIALI = ("progetto", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
TIPI_RIF = {"pubblicazione", "brevetto", "progetto", "prodotto_o_soluzione", "altro"}
FASI = {"partenza", "arrivo"}
DOC_CATEGORIE = {"pubblicazione", "brevetto", "scheda_progetto", "rapporto_di_prova", "documento_interno", "altro"}
FONTI = {"call_o_topic", "definizione_trl", "proposta"}
DEF_FONTI = {"call_o_topic", "definizione_trl"}  # dove si legge la definizione dei livelli di TRL
LISTS = ("riferimenti", "definizioni_trl", "trl", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered",
         "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
READ_KEYS = {"testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
RIF_CONTENT = ("descrizione", "riferimento", "differenza_dichiarata")
RIF_KEYS = {"id", "tipo"} | set(RIF_CONTENT) | READ_KEYS
DEF_KEYS = {"id", "livello", "numero"} | READ_KEYS
TRL_CONTENT = ("componente", "livello")
TRL_KEYS = {"id", "fase", "numero", "definizione_id"} | set(TRL_CONTENT) | READ_KEYS
REQ_STATUSES = {"VERIFICATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "NON_APPLICABILE"}
CLOSED = ("VERIFICATO", "DICHIARATO", "NON_APPLICABILE")
# Un livello si scrive come detto o letto («TRL 4», «livello 6»), senza definizione: la definizione si legge in
# `definizioni_trl.testo_letto`.
LIVELLO_RE = re.compile(r"^\s*(?:TRL|livello)\s*\d{1,2}\s*$", re.I)
EXTRA_KEY_PARTS = ("novita", "originalit", "avanzamento", "grado_innov", "livello_innov", "beyond", "oltre_stato",
                   "maturita_valut", "trl_raggiunt", "trl_stimat", "esito")
INNOVATION = [
    r"\b(?:è|sono|risulta|risultano|appare|appaiono|sarebbe|sarebbero|sarà)\s+(?:\w+\s+)?(?:altamente\s+|fortemente\s+|"
    r"davvero\s+|realmente\s+)?(?:innovativ|nuov|inedit|original|rivoluzionari|dirompent|unic|pionieristic|all'avanguardia)\w*",
    r"\b(?:altamente|fortemente|davvero|realmente|profondamente)\s+innovativ\w+|\b(?:rivoluzionari\w+|dirompent\w+|"
    r"disruptive|pionieristic\w+|all'avanguardia|cutting[- ]edge|first[- ]of[- ]a[- ]kind|primo\s+al\s+mondo|"
    r"unic\w+\s+(?:al\s+mondo|sul\s+mercato|in\s+europa))\b",
    r"\b(?:va|vanno|andrà|andranno|andrebbe|spinge|spingono|porta|portano|è|sono|risulta|si\s+colloca\w*)\s+(?:\w+\s+)?"
    r"oltre\s+(?:lo\s+)?stato\s+dell'arte\b|\b(?:supera|superano|superando|superato|superata)\s+(?:lo\s+)?stato\s+"
    r"dell'arte\b|\b(?:goes|go|is|are|moves?)\s+beyond\s+(?:the\s+)?state[- ]of[- ]the[- ]art\b",
    r"\b(?:avanzament\w+|progress\w+|salto|miglioramento)\s+(?:\w+\s+)?(?:significativ|notevol|rilevant|sostanzial|"
    r"importan|decisiv|chiar|netto|netta)\w*",
    r"\bnovità\s+(?:\w+\s+)?(?:assolut|significativ|rilevant|sostanzial|important|chiar|real)\w*",
    r"\bnon\s+esist\w+\s+(?:ancora\s+)?(?:\w+\s+){0,2}?(?:soluzion|tecnologi|prodott|alternativ|approcc)\w*|"
    r"\bnessun\w*\s+(?:altr\w+\s+)?(?:soluzion|tecnologi|prodott|concorrent|alternativ)\w*\s+(?:esist|simil|paragonabil|equivalent)",
    r"\b(?:trl|livello)\s*\d*\s+(?:\w+\s+)?(?:raggiunt|dimostrat|validat|conseguit|garantit|assicurat|cert)\w*|"
    r"\b(?:raggiungerà|raggiungeranno|arriverà|arriveranno|sarà\s+a|saranno\s+a)\s+(?:un\s+)?(?:trl|livello)\b",
]
EXTRA_MERIT = INNOVATION + vc.QUALITY_JUDGEMENT + vc.CAUSAL_CLAIM + vc.PROMISE
CONTENT_PATH_RE = re.compile(r"^/(?:riferimenti\[\d+\]/(?:descrizione|riferimento|differenza_dichiarata)|"
                             r"definizioni_trl\[\d+\]/livello|trl\[\d+\]/(?:componente|livello))$")


def lenient(path):
    """Valori dei fatti; riferimenti, differenze, componenti e livelli come detti o letti."""
    return vc.is_value_path(path) or CONTENT_PATH_RE.match(path) is not None


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, merit=vc.MERIT_DESIGN,
                              lenient=lenient)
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

    # Stato dell'arte: riferimenti dichiarati (aperti finché non si leggono) o letti in un testo incollato o fornito.
    open_r, targets, rif = vc.check_register(
        doc["riferimenti"], errs, label="riferimento", keys=RIF_KEYS, by_id=by_id, docs=docs, enums={"tipo": TIPI_RIF},
        optional_text=RIF_CONTENT[1:], as_written=RIF_CONTENT, as_said=RIF_CONTENT, null_when_unresolved=RIF_CONTENT[1:])
    # Definizioni di TRL: solo lette (mai a memoria), nella call o nel testo della definizione incollati.
    open_d, t_d, defs = vc.check_register(
        doc["definizioni_trl"], errs, label="definizione TRL", keys=DEF_KEYS, by_id=by_id, docs=docs,
        required_text=("livello",), as_written=("livello",), allowed=REQ_STATUSES, read_only=True)
    for i, d in enumerate(doc["definizioni_trl"], 1):
        if not isinstance(d, dict):
            continue
        lab = f"definizione TRL {i}"
        if d.get("status") != "CONFLITTO_FONTI" and d.get("examined") is True and not any(
                by_id.get(x, {}).get("categoria") in DEF_FONTI and by_id[x].get("examined") is True
                for x in d.get("fonti_ids") or [] if isinstance(x, str)):
            errs.append(f"{lab}: la definizione si legge nella call o nel testo della definizione di TRL incollati (fonti_ids "
                        "con una fonte call_o_topic o definizione_trl esaminata): mai a memoria")
        if d.get("status") == "VERIFICATO" and vc.is_placeholder(d.get("testo_letto")):
            errs.append(f"{lab}: la definizione è il testo letto (testo_letto), come scritto")
        vc.check_number_as_written(d, lab, errs, text_field="livello")
    open_t, t_t, trl = vc.check_register(
        doc["trl"], errs, label="TRL", keys=TRL_KEYS, by_id=by_id, docs=docs, enums={"fase": FASI}, required_text=(),
        optional_text=TRL_CONTENT, as_written=TRL_CONTENT, as_said=TRL_CONTENT,
        null_when_unresolved=("livello", "numero", "definizione_id"), closed=CLOSED, proposta=TRL_CONTENT)
    senza_def = []
    for i, t in enumerate(doc["trl"], 1):
        if not isinstance(t, dict):
            continue
        lab = f"TRL {i}"
        lv = t.get("livello")
        if isinstance(lv, str) and not LIVELLO_RE.match(lv):
            errs.append(f"{lab}: livello come detto o scritto, senza definizione («TRL 4», «livello 6»): la definizione si legge "
                        "in definizioni_trl, mai a memoria")
        if t.get("status") in vc.KNOWN and (lv is None or t.get("numero") is None):
            errs.append(f"{lab}: un TRL dichiarato o letto riporta il livello come detto o scritto e il suo numero")
        vc.check_number_as_written(t, lab, errs, text_field="livello")
        if t.get("status") == "PROPOSTA" and (t.get("numero") is not None or t.get("definizione_id") is not None):
            errs.append(f"{lab}: PROPOSTA è una casella vuota: numero e definizione_id null")
        did = t.get("definizione_id")
        if did is not None:
            if did not in defs:
                errs.append(f"{lab}: definizione_id '{did}' non è l'id di una definizione di TRL letta")
            elif defs[did].get("numero") != t.get("numero"):
                errs.append(f"{lab}: definizione_id '{did}' riguarda un altro livello: si collega la definizione letta con lo "
                            "stesso numero")
        elif t.get("status") in vc.KNOWN and isinstance(t.get("id"), str):
            senza_def.append(t["id"])
    for a, b, what in ((rif, defs, "riferimenti e definizioni"), (rif, trl, "riferimenti e TRL"), (defs, trl, "definizioni e TRL")):
        dup = set(a) & set(b)
        if dup:
            errs.append(f"id ripetuti fra {what}: " + ", ".join(sorted(dup)))

    targets.update(t_d)
    targets.update(t_t)
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc,
                       sections=("riferimenti", "definizioni_trl", "trl"))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    fasi = {t.get("fase") for t in doc["trl"] if isinstance(t, dict)}
    missing = sorted(FASI - fasi)
    if missing and not (blocked_data or blocked_fonti):
        errs.append("trl: la scheda operativa presenta il TRL di partenza e quello di arrivo (dichiarati, letti, caselle "
                    "PROPOSTA da compilare o NON_APPLICABILE); mancano: " + ", ".join(missing))
    extra = [] if doc["riferimenti"] else ["nessun riferimento sullo stato dell'arte"]
    if senza_def:
        extra.append("TRL senza la definizione letta del livello (" + ", ".join(senza_def) + ")")
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id,
                     registers=("riferimenti", "definizioni_trl", "trl"), open_items=open_r or open_d or open_t,
                     open_reason="riferimenti dichiarati e non letti, definizioni o TRL da confermare o in conflitto, caselle "
                                 "PROPOSTA da compilare", ask_text=False, extra_blockers=extra)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_innovation_assessment.py", validate))
