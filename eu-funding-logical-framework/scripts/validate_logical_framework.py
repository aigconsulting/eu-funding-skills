#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-logical-framework (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_logical_framework.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto, organizzazione) e la call o il topic, le righe della matrice del quadro logico (obiettivo generale, obiettivo
specifico, output, attività) con logica d'intervento, indicatore, baseline, target, fonte di verifica e assunzioni SOLO
come dichiarati dall'utente o letti in un testo incollato ed esaminato, il collegamento di ogni riga alla riga del livello
superiore, caselle PROPOSTA senza contenuto solo per un livello senza righe, la matrice intera nella scheda operativa,
numeri solo come scritti o detti, documenti, fonti da consultare per categoria, domande, rinvii e rifiuti, l'esito
determinato dalle regole e, in modo euristico, l'assenza di giudizi sulla logica verticale od orizzontale, di nessi
causali dati per dimostrati, di indicatori, baseline o target proposti e di promesse. NON giudica la matrice e NON verifica
che i testi dicano quanto riportato.
"""
import pathlib, re, sys, unicodedata

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc


def fold(t):
    """Testo senza accenti, minuscolo, spazi ridotti (confronto della descrizione di una riga NON_APPLICABILE)."""
    if not isinstance(t, str):
        return ""
    t = unicodedata.normalize("NFKD", t)
    return " ".join("".join(c for c in t if not unicodedata.combining(c)).casefold().split())

SELF = "eu-funding-logical-framework"
FATTI = ("progetto", "organizzazione", "opportunita")
ESSENZIALI = ("progetto", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
LIVELLI = ("obiettivo_generale", "obiettivo_specifico", "output", "attivita")  # dall'alto in basso
CELLE = ("indicatore", "baseline", "target", "fonte_di_verifica")  # per chiudere una riga (tranne le attività)
CONTENT = ("descrizione",) + CELLE + ("assunzioni",)
DOC_CATEGORIE = {"bozza_proposta", "studio_o_dati", "documento_interno", "altro"}
FONTI = {"call_o_topic", "modello_della_proposta"}
LISTS = ("righe", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
READ_KEYS = {"testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
RIGA_KEYS = {"id", "livello", "superiore_id"} | set(CONTENT) | READ_KEYS
CLOSED = ("VERIFICATO", "DICHIARATO", "NON_APPLICABILE")
EXTRA_KEY_PARTS = ("qualita", "coerenz", "solidit", "robustezz", "plausibil", "logica_verticale", "logica_orizzontale",
                   "target_propost", "baseline_stimat", "valore_atteso", "valore_suggerit", "kpi", "smart")
LOGFRAME = [
    r"\b(?:logica|matrice|quadro\s+logico|catena|impianto|struttura)\s+(?:verticale\s+|orizzontale\s+|d'intervento\s+|"
    r"dei\s+risultati\s+)?(?:è\s+|risulta\s+|appare\s+|sembra\s+)?(?:molto\s+|ben\s+)?(?:solid|coerent|robust|costruit|"
    r"convincent|credibil|plausibil|fondat|equilibrat|corrett|rispettat|verificat|tien|regg)\w*",
    r"\b(?:indicator\w*|baseline|target|valor[ei])\s+(?:\w+\s+)?(?:stimat|ipotizzat|propost|suggerit|indicativ|plausibil|"
    r"tipic|standard|realistic|raggiungibil|ambizios|prudent|smart|pertinent|misurabil)\w*",
    r"\b(?:sarà|saranno|verrà|verranno)\s+(?:sicuramente\s+|certamente\s+)?(?:raggiunt|superat|centrat|conseguit)\w*",
]
EXTRA_MERIT = LOGFRAME + vc.QUALITY_JUDGEMENT + vc.CAUSAL_CLAIM + vc.PROMISE + vc.OUTCOME_FORECAST
CONTENT_PATH_RE = re.compile(r"^/righe\[\d+\]/(?:" + "|".join(CONTENT) + r")$")


def lenient(path):
    """Valori dei fatti e celle della matrice come dette o lette (i numeri li controlla check_as_said/as_written)."""
    return vc.is_value_path(path) or CONTENT_PATH_RE.match(path) is not None


def check_levels(righe, index, errs):
    """Ogni riga sotto l'obiettivo generale si collega (superiore_id) a una riga del livello immediatamente superiore;
    l'obiettivo generale non ha superiore. Restituisce gli id delle righe dichiarate o lette senza collegamento."""
    rank = {lv: i for i, lv in enumerate(LIVELLI)}
    unlinked = []
    for i, r in enumerate(righe, 1):
        if not isinstance(r, dict) or r.get("livello") not in rank:
            continue
        lab, sup = f"riga {i}", r.get("superiore_id")
        if r["livello"] == LIVELLI[0]:
            if sup is not None:
                errs.append(f"{lab}: l'obiettivo generale è il livello più alto: superiore_id null")
            continue
        if sup is None:
            if r.get("status") in vc.KNOWN and isinstance(r.get("id"), str):
                unlinked.append(r["id"])
            continue
        up = index.get(sup) if isinstance(sup, str) else None
        if up is None:
            errs.append(f"{lab}: superiore_id '{sup}' non è l'id di una riga della matrice")
        elif sup == r.get("id"):
            errs.append(f"{lab}: superiore_id non è la riga stessa")
        elif up.get("livello") != LIVELLI[rank[r["livello"]] - 1]:
            errs.append(f"{lab}: superiore_id collega la riga al livello immediatamente superiore "
                        f"({LIVELLI[rank[r['livello']] - 1]}), non a '{up.get('livello')}'")
    return unlinked


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, merit=vc.MERIT_DESIGN,
                              lenient=lenient)
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.EU_SKILLS if skills is None else set(skills)) - {SELF}
    for k in FATTI:
        if not vc.check_fact(doc[k], k, errs, identity=(k in ("progetto", "opportunita"))):
            return errs
    st = {k: doc[k].get("status") for k in FATTI}
    by_id = vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)
    docs = vc.doc_index(doc["documenti"])

    open_r, targets, righe = vc.check_register(
        doc["righe"], errs, label="riga", keys=RIGA_KEYS, by_id=by_id, docs=docs, enums={"livello": set(LIVELLI)},
        required_text=("descrizione",), optional_text=CONTENT[1:], as_written=CONTENT, as_said=CONTENT,
        null_when_unresolved=CONTENT, null_when_not_applicable=CONTENT[1:], closed=CLOSED, proposta=CONTENT, conflict_form=True)
    vc.check_proposta_slots(doc["righe"], errs, label="riga", field="livello", mandatory=LIVELLI)
    unlinked = check_levels(doc["righe"], righe, errs)
    # Seconda prova cieca UE, Tema 11: una riga NON_APPLICABILE non letta porta come descrizione le parole dell'utente
    # (citate nella nota) o il nome del livello, mai una descrizione inventata («attività del progetto»).
    for i, r in enumerate(doc["righe"], 1):
        if not isinstance(r, dict) or r.get("status") != "NON_APPLICABILE" or r.get("examined") is True:
            continue
        d = fold(r.get("descrizione"))
        said = [fold(q.strip("«»")) for q in vc.QUOTE_RE.findall(r.get("note") or "")]
        if d and d != fold(str(r.get("livello")).replace("_", " ")) and not any(d in q for q in said):
            errs.append(f"riga {i}: riga NON_APPLICABILE non letta: descrizione con le parole dell'utente citate nella nota o "
                        "con il nome del livello, mai una descrizione aggiunta")
    incomplete = [r["id"] for r in doc["righe"] if isinstance(r, dict) and r.get("status") in vc.KNOWN
                  and r.get("livello") != "attivita" and any(r.get(c) is None for c in CELLE) and isinstance(r.get("id"), str)]
    targets = {k: s for k, s in targets.items() if s != "PROPOSTA"}
    # Una riga dichiarata o letta senza una cella o senza collegamento resta aperta: una domanda può chiederla.
    targets.update({x: "DA_CONFERMARE" for x in incomplete + unlinked})
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("righe",), slots=True)
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    present = {r.get("livello") for r in doc["righe"] if isinstance(r, dict)}
    missing = [lv for lv in LIVELLI if lv not in present]
    if missing and not (blocked_data or blocked_fonti):
        errs.append("righe: la scheda operativa presenta la matrice intera, almeno una riga per livello (dichiarata, letta, "
                    "casella PROPOSTA o NON_APPLICABILE); mancano: " + ", ".join(missing))
    extra = []
    if incomplete:
        extra.append("righe senza indicatore, baseline, target o fonte di verifica dichiarati o letti")
    if unlinked:
        extra.append("righe senza collegamento alla riga del livello superiore")
    vc.outcome_rules(doc, errs, subject_scope=True,
                     facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id, registers=("righe",),
                     open_items=open_r, open_reason="caselle PROPOSTA da compilare o confermare, righe da confermare, non "
                                                    "verificabili o in conflitto", ask_text=False, extra_blockers=extra)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_logical_framework.py", validate))
