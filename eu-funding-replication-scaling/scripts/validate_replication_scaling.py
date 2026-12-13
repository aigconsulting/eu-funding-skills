#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-replication-scaling (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_replication_scaling.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto, organizzazione), le condizioni di replicabilità e trasferibilità (requisiti tecnici e normativi, capacità,
risorse, adattamenti, dipendenze) come dichiarate dall'utente o lette nei testi incollati, oppure caselle PROPOSTA vuote
per tipo, i contesti target SOLO come dichiarati o letti, con la modalità (replicazione, trasferimento, aumento di scala)
come detta e le condizioni collegate, numeri solo come scritti o detti, documenti, fonti da consultare per categoria,
domande, rinvii e rifiuti, l'esito determinato dalle regole e, in modo euristico, l'assenza di previsioni di diffusione,
di potenziali di scala stimati e di giudizi di replicabilità. NON valuta la replicabilità e NON verifica che i testi dicano
quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-replication-scaling"
FATTI = ("progetto", "organizzazione")
ESSENZIALI = ("progetto", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
TIPI = {"requisito_tecnico", "requisito_normativo", "capacita_organizzativa", "risorse", "adattamento_necessario",
        "dipendenza", "altro"}
MODALITA = {"replicazione", "trasferimento", "aumento_di_scala", None}
# Caselle PROPOSTA (Tema 6): solo con il registro senza voci, una per ciascun tipo tranne `altro`.
SLOT_TIPI = ("requisito_tecnico", "requisito_normativo", "capacita_organizzativa", "risorse", "adattamento_necessario",
             "dipendenza")
DOC_CATEGORIE = {"rapporto_pilota", "studio_o_evidenza", "accordo_o_lettera_di_interesse", "documento_interno", "altro"}
FONTI = {"call_o_topic", "proposta"}
LISTS = ("condizioni", "contesti_target", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered",
         "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
READ_KEYS = {"testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
COND_KEYS = {"id", "tipo", "descrizione"} | READ_KEYS
CTX_KEYS = {"id", "descrizione", "modalita", "condizioni_ids"} | READ_KEYS
CLOSED = ("VERIFICATO", "DICHIARATO", "NON_APPLICABILE")
EXTRA_KEY_PARTS = ("potenzial", "scalabilit", "replicabilit", "trasferibilit", "diffusione_prev", "adozione_prev",
                   "previsione", "probabil", "esito")
SCALING = [
    r"\bpotenzial\w*\s+(?:\w+\s+)?(?:di\s+)?(?:replicazion|replicabilit|scal|trasferibilit|diffusion|mercato|adozion|"
    r"crescit)\w*\s+(?:\w+\s+)?(?:è\s+|risulta\s+)?(?:alt|elevat|ampi|enorm|signific|rilevant|bass|limitat|illimitat|notevol)\w*|"
    r"\b(?:alt|elevat|ampi|enorm|signific|rilevant|forte|notevol)\w*\s+potenzial\w*",
    r"\b(?:facilmente|agevolmente|immediatamente|pienamente|ampiamente|rapidamente)\s+(?:replicabil|trasferibil|scalabil|"
    r"adattabil|esportabil|estendibil)\w*",
    r"\b(?:è|sono|risulta|risultano|appare|appaiono|sarebbe|sarebbero|sarà|saranno)\s+(?:\w+\s+)?(?:replicabil|"
    r"trasferibil|scalabil|esportabil|estendibil|generalizzabil)\w*",
    r"\b(?:sarà|saranno|verrà|verranno|potrà|potranno)\s+(?:\w+\s+)?(?:adottat|replicat|diffus|estes|trasferit|scalat|"
    r"applicat)\w*",
    r"\b(?:diffusione|adozione|replicazione|espansione|crescita)\s+(?:\w+\s+)?(?:previst|attes|stimat|probabil|potenzial|"
    r"realistic|garantit|cert)\w*",
    r"\b(?:raggiungibil\w+|raggiungerà|raggiungeranno|coinvolgerà|coinvolgeranno|servirà|serviranno)\b",
]
EXTRA_MERIT = SCALING + vc.QUALITY_JUDGEMENT + vc.CAUSAL_CLAIM + vc.PROMISE
CONTENT_PATH_RE = re.compile(r"^/(?:condizioni|contesti_target)\[\d+\]/descrizione$")


def lenient(path):
    """Valori dei fatti; descrizioni di condizioni e contesti come dette o lette (numeri controllati a parte)."""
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

    open_c, targets, condizioni = vc.check_register(
        doc["condizioni"], errs, label="condizione", keys=COND_KEYS, by_id=by_id, docs=docs, enums={"tipo": TIPI},
        as_written=("descrizione",), as_said=("descrizione",), closed=CLOSED, proposta=("descrizione",))
    vc.check_proposta_slots(doc["condizioni"], errs, label="condizione", field="tipo", mandatory=SLOT_TIPI, only_if_empty=True)
    # Contesti target: solo dichiarati dall'utente o letti (mai proposti dalla skill).
    open_t, t_t, contesti = vc.check_register(
        doc["contesti_target"], errs, label="contesto target", keys=CTX_KEYS, by_id=by_id, docs=docs,
        enums={"modalita": MODALITA}, as_written=("descrizione",), as_said=("descrizione",), closed=CLOSED)
    for i, c in enumerate(doc["contesti_target"], 1):
        if not isinstance(c, dict):
            continue
        vc.check_ids(c.get("condizioni_ids"), condizioni, f"contesto target {i}", errs, "condizioni_ids")
    dup = set(condizioni) & set(contesti)
    if dup:
        errs.append("id ripetuti fra condizioni e contesti target: " + ", ".join(sorted(dup)))

    targets.update(t_t)
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc,
                       sections=("condizioni", "contesti_target"))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    if not doc["condizioni"] and not (blocked_data or blocked_fonti):
        errs.append("condizioni: la scheda operativa presenta almeno una condizione (dichiarata, letta o casella PROPOSTA per "
                    "tipo da compilare)")
    extra = [] if doc["contesti_target"] else ["nessun contesto target dichiarato o letto"]
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id,
                     registers=("condizioni", "contesti_target"), open_items=open_c or open_t,
                     open_reason="caselle PROPOSTA da compilare, condizioni o contesti da confermare, non verificabili o in "
                                 "conflitto", ask_text=False, extra_blockers=extra)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_replication_scaling.py", validate))
