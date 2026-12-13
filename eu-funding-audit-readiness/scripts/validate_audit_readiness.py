#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-audit-readiness (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_audit_readiness.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto, beneficiario) e il controllo come dichiarato o letto, la lista delle evidenze richieste per un audit o un
controllo LETTE nel testo incollato ed esaminato (Grant Agreement, allegati, guida del programma, richiesta
dell'auditor) con parole e punto, o dichiarate dall'utente (aperte), la disponibilità di ciascuna evidenza come
documento fornito o come dichiarata dall'utente (mai giudicata), documenti, fonti da consultare per categoria, domande,
rinvii e rifiuti, l'esito determinato dalle regole e, in modo euristico, l'assenza di giudizi «pronto/non pronto per
l'audit», di adeguatezza delle evidenze, di rischi di rettifica stimati, di tassi di errore, di previsioni e di azioni
date per fatte. NON verifica che la lista comprenda tutte le evidenze e NON verifica che i documenti dicano quanto
riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-audit-readiness"
FATTI = ("progetto", "beneficiario", "controllo")
ESSENZIALI = ("progetto", "beneficiario")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
AREE = {"costi_del_personale", "altri_costi_diretti", "subappalti_e_acquisti", "costi_indiretti",
        "realizzazione_tecnica", "conservazione_e_accesso", "altro"}
DISPONIBILITA = {"documento_fornito", "dichiarato_disponibile", "dichiarato_non_disponibile", None}
DOC_CATEGORIE = {"giustificativo_di_costo", "registro_delle_ore", "rendiconto_o_report", "contratto_o_ordine",
                 "comunicazione_agenzia_o_autorita", "documento_interno", "altro"}
FONTI = vc.FONTI_GA - {"amendment"} | {"richiesta_di_audit", "linee_guida_programma"}
LISTS = ("evidenze", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
EV_KEYS = {"id", "area", "descrizione", "disponibilita", "testo_letto", "riferimento_fonte", "fonti_ids",
           "documenti_ids"} | vc.META
EXTRA_KEY_PARTS = ("pront", "readiness", "rettific", "tasso_di_errore", "error_rate", "rischio", "esito_audit", "rilievi",
                   "adeguat", "copertura", "completezza")
# Nessun giudizio di prontezza o di esito del controllo (la skill elenca le evidenze richieste, non le giudica).
AUDIT_READY = [
    r"\bpront[oaie]\s+(?:per\s+(?:l'\s*|il\s+|la\s+|i\s+)?|all'\s*|al\s+)?(?:audit|controll\w+|verific\w+|ispezion\w+)",
    r"\b(?:prontezza|readiness)\b",
    r"\b(?:audit|controllo|verifica|ispezione)\s+(?:è\s+|sarà\s+|risulta\s+)?(?:superat\w+|passat\w+|positiv\w+|"
    r"negativ\w+|senza\s+rilievi|tranquill\w+|a\s+rischio)\b",
    r"\b(?:nessun\s+rilievo|senza\s+rilievi|tutto\s+in\s+ordine|tutto\s+a\s+posto|documentazione\s+complet\w+|"
    r"evidenz\w+\s+(?:sufficient\w+|insufficient\w+|complet\w+|carent\w+|solid\w+|debol\w+))\b",
    r"\brischi\w*\s+(?:di\s+)?(?:rettific\w+|decurtazion\w+|tagli\w*|rilievi|errore)\b",
]
EXTRA_MERIT = AUDIT_READY + vc.COST_DECIDED + vc.RISK_ESTIMATE + vc.TIME_FORECAST + vc.ACTION_CLAIM + vc.PROMISE
DECL_RE = re.compile(r"\b(messagg\w+|dichiar\w+)", re.I)


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT)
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

    open_items, targets, _ = vc.check_register(
        doc["evidenze"], errs, label="evidenza", keys=EV_KEYS, by_id=by_id, docs=docs,
        enums={"area": AREE, "disponibilita": DISPONIBILITA})
    for i, e in enumerate(doc["evidenze"], 1):
        if not isinstance(e, dict):
            continue
        lab, disp = f"evidenza {i}", e.get("disponibilita")
        provided = [x for x in e.get("documenti_ids") or [] if isinstance(x, str) and docs.get(x, {}).get("fornito") is True]
        if disp == "documento_fornito" and not provided:
            errs.append(f"{lab}: disponibilita documento_fornito: documenti_ids indica il documento fornito ed esaminato "
                        "(un documento citato e non fornito è dichiarato_disponibile)")
        if disp in ("dichiarato_disponibile", "dichiarato_non_disponibile") and provided:
            errs.append(f"{lab}: disponibilita {disp} con un documento fornito collegato: usare documento_fornito")
        if disp in ("dichiarato_disponibile", "dichiarato_non_disponibile") and not (
                isinstance(e.get("note"), str) and DECL_RE.search(e["note"])):
            errs.append(f"{lab}: disponibilita {disp}: la nota cita il messaggio dell'utente che la dichiara")
        if e.get("status") == "NON_APPLICABILE" and disp is not None:
            errs.append(f"{lab}: NON_APPLICABILE: disponibilita null (l'evidenza non riguarda il controllo)")
        if disp is None and e.get("status") != "NON_APPLICABILE":
            open_items = True  # disponibilità non ancora detta
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("evidenze",))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    if vc.examined_categories(by_id) & {"grant_agreement", "richiesta_di_audit"} and not doc["evidenze"]:
        errs.append("evidenze: un testo con le evidenze richieste è incollato ed esaminato: la lista riporta almeno "
                    "un'evidenza letta")
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id, registers=("evidenze",),
                     open_items=open_items,
                     open_reason="evidenze dichiarate e non lette, da confermare, in conflitto o con disponibilità non detta",
                     primary="grant_agreement",
                     extra_blockers=() if doc["evidenze"] else ("nessuna evidenza letta o dichiarata",))
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_audit_readiness.py", validate))
