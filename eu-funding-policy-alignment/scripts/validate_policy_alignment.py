#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-policy-alignment (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_policy_alignment.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto, organizzazione), il registro delle politiche e priorità UE SOLO citate nella call, nel work programme o nel
documento politico incollati (nome e descrizione con i numeri del testo letto: nessuna politica o target a memoria), i
collegamenti fra ciascuna politica e il passaggio del progetto che l'utente o la proposta incollata vi collegano (sezione e
passaggio come detti o scritti, oppure caselle PROPOSTA vuote), documenti, fonti da consultare per categoria, domande,
rinvii e rifiuti, l'esito determinato dalle regole e, in modo euristico, l'assenza di giudizi sul grado di allineamento o
sul contributo. NON valuta l'allineamento e NON verifica che i testi dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-policy-alignment"
FATTI = ("progetto", "organizzazione")
ESSENZIALI = ("progetto", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
DOC_CATEGORIE = {"strategia_territoriale", "documento_interno", "altro"}
FONTI = {"call_o_topic", "work_programme", "documento_politico", "proposta"}
POLICY_FONTI = {"call_o_topic", "work_programme", "documento_politico"}  # dove si leggono politiche e priorità
LISTS = ("politiche", "collegamenti", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
READ_KEYS = {"testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
POL_TEXT = ("nome", "descrizione")
POL_KEYS = {"id"} | set(POL_TEXT) | READ_KEYS
LINK_CONTENT = ("sezione", "passaggio")
LINK_KEYS = {"id", "politica_id"} | set(LINK_CONTENT) | READ_KEYS
REQ_STATUSES = {"VERIFICATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "NON_APPLICABILE"}
CLOSED = ("VERIFICATO", "DICHIARATO", "NON_APPLICABILE")
EXTRA_KEY_PARTS = ("allineament", "grado", "forza", "coerenz", "contributo_stim", "pertinenz", "esito")
ALIGNMENT = [
    r"\ballineament\w*\s+(?:\w+\s+)?(?:fort\w*|pien\w+|total\w+|elevat\w+|alt\w+|buon\w+|debol\w+|scars\w+|parzial\w+|"
    r"ottim\w+|chiar\w+|eviden\w+|dirett\w+|indirett\w+|significativ\w+|solid\w+|stretto|stretta|perfett\w+)",
    r"\b(?:fort[ei]|pien[oa]|total[ei]|elevat[oa]|alt[oa]|buon[oa]?|debol[ei]|scars[oa]|ottim[oa]|chiar[oa]|perfett[oa]|"
    r"strett[oa]|massim[oa]|solid[oa])\s+(?:grado\s+di\s+)?(?:allineament|coerenz|aderenz|contribut)\w*",
    r"\b(?:pienamente|fortemente|perfettamente|chiaramente|totalmente|strettamente|ben|molto|del\s+tutto)\s+(?:allineat|"
    r"coerent|in\s+linea|rispondent|aderent)\w*",
    r"\b(?:è|sono|risulta|risultano|appare|appaiono|sarebbe|sarebbero)\s+(?:\w+\s+)?(?:allineat|in\s+linea\s+con|coerent|"
    r"rispondent|aderent|funzional)\w*",
    r"\bcontribui\w+\s+(?:in\s+modo\s+|in\s+misura\s+)?(?:significativ|decisiv|rilevant|sostanzial|concret|fort|diretto|"
    r"chiar|import)\w*|\bcontribut\w+\s+(?:significativ|decisiv|rilevant|sostanzial|fort|chiar|import|concret)\w*",
    r"\b(?:risponde|rispondono|soddisfa|soddisfano|attua|attuano|realizza|realizzano)\s+(?:pienamente\s+|direttamente\s+)?"
    r"(?:alla|alle|agli|al|ai|la|le|gli|il|i)\s+(?:\w+\s+)?(?:priorit|politic|obiettiv|strategi|target)\w*",
]
EXTRA_MERIT = ALIGNMENT + vc.QUALITY_JUDGEMENT + vc.CAUSAL_CLAIM + vc.PROMISE
CONTENT_PATH_RE = re.compile(r"^/(?:politiche\[\d+\]/nome|collegamenti\[\d+\]/(?:sezione|passaggio))$")


def lenient(path):
    """Valori dei fatti; nome della politica come scritto; sezione e passaggio come detti o letti."""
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

    # Politiche e priorità: solo citate nella call, nel work programme o nel documento politico incollati.
    open_p, targets, politiche = vc.check_register(
        doc["politiche"], errs, label="politica", keys=POL_KEYS, by_id=by_id, docs=docs, required_text=POL_TEXT,
        as_written=POL_TEXT, allowed=REQ_STATUSES, read_only=True)
    for i, p in enumerate(doc["politiche"], 1):
        if isinstance(p, dict) and p.get("examined") is True and p.get("status") != "CONFLITTO_FONTI" and not any(
                by_id.get(x, {}).get("categoria") in POLICY_FONTI and by_id[x].get("examined") is True
                for x in p.get("fonti_ids") or [] if isinstance(x, str)):
            errs.append(f"politica {i}: si legge nella call, nel work programme o nel documento politico incollati (fonti_ids "
                        "con una fonte call_o_topic, work_programme o documento_politico esaminata): nessuna politica o target "
                        "UE a memoria, né presa dalla proposta")
    seen_names = {}
    for i, p in enumerate(doc["politiche"], 1):
        if isinstance(p, dict) and isinstance(p.get("nome"), str) and p["nome"].strip():
            key = " ".join(p["nome"].lower().split())
            if key in seen_names:
                errs.append(f"politica {i}: stesso nome della politica {seen_names[key]}: una politica, una voce (le altre "
                            "fonti in fonti_ids e i punti in source_ref)")
            else:
                seen_names[key] = i
    open_l, t_l, links = vc.check_register(
        doc["collegamenti"], errs, label="collegamento", keys=LINK_KEYS, by_id=by_id, docs=docs, required_text=(),
        optional_text=LINK_CONTENT, as_written=("passaggio",), as_said=LINK_CONTENT, null_when_unresolved=LINK_CONTENT,
        closed=CLOSED, proposta=LINK_CONTENT)
    for i, l in enumerate(doc["collegamenti"], 1):
        if not isinstance(l, dict):
            continue
        lab = f"collegamento {i}"
        vc.check_as_written(l, "sezione", lab, errs, sources=("testo_letto", "riferimento_fonte"))
        if l.get("politica_id") not in politiche:
            errs.append(f"{lab}: politica_id '{l.get('politica_id')}' non è l'id di una politica del registro")
        if l.get("status") in vc.KNOWN and l.get("passaggio") is None:
            errs.append(f"{lab}: un collegamento dichiarato o letto riporta il passaggio del progetto come detto o scritto")
    dup = set(politiche) & set(links)
    if dup:
        errs.append("id ripetuti fra politiche e collegamenti: " + ", ".join(sorted(dup)))

    targets.update(t_l)
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("politiche", "collegamenti"))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    if vc.examined_categories(by_id) & POLICY_FONTI and not doc["politiche"] and not (blocked_data or blocked_fonti):
        errs.append("politiche: la call, il work programme o il documento politico sono incollati ed esaminati: il registro "
                    "riporta almeno una politica o priorità letta (o l'utente dichiara NON_APPLICABILE la fonte)")
    by_pol = {}
    for l in doc["collegamenti"]:
        if isinstance(l, dict):
            by_pol.setdefault(l.get("politica_id"), []).append(l.get("status"))
    attive = [p for p in doc["politiche"] if isinstance(p, dict) and p.get("status") != "NON_APPLICABILE"]
    if not (blocked_data or blocked_fonti):
        bare = [p.get("id") for p in attive if not by_pol.get(p.get("id"))]
        if bare:
            errs.append("collegamenti: nella scheda operativa ogni politica letta ha almeno un collegamento al progetto "
                        "(dichiarato, letto o casella PROPOSTA da compilare); mancano: " + ", ".join(map(str, bare)))
    extra = [] if doc["politiche"] else ["nessuna politica o priorità letta"]
    if any(not any(s in CLOSED for s in by_pol.get(p.get("id"), [])) for p in attive):
        extra.append("politiche senza un passaggio del progetto collegato e chiuso")
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id,
                     registers=("politiche", "collegamenti"), open_items=open_p or open_l,
                     open_reason="politiche da confermare o in conflitto, caselle PROPOSTA da compilare, collegamenti da "
                                 "confermare", extra_blockers=extra)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_policy_alignment.py", validate))
