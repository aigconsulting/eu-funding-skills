#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-impact-assessment (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_impact_assessment.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto, organizzazione), gli outcome e gli impatti attesi SOLO come letti nella call o nel topic incollati, i percorsi
d'impatto (scientifico, economico e tecnologico, sociale) con risultato, destinatari e descrizione SOLO come dichiarati
dall'utente o letti in un testo incollato (numeri nel testo letto o nella citazione «…» dell'utente), il collegamento
fra percorsi e attesi, la struttura per dimensione nella scheda operativa, caselle PROPOSTA della skill senza contenuto,
documenti, fonti da consultare per categoria, domande, rinvii e rifiuti, l'esito determinato dalle regole e, in modo
euristico, l'assenza di stime quantitative dell'impatto, di giudizi sull'eccellenza o l'ambizione, di nessi dati per
dimostrati e di promesse. NON valuta l'impatto e NON verifica che i testi dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-impact-assessment"
FATTI = ("progetto", "organizzazione")
ESSENZIALI = ("progetto", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
TIPI_ATTESI = {"expected_outcome", "expected_impact"}
DIMENSIONI = ("scientifico", "economico_tecnologico", "sociale")
DOC_CATEGORIE = {"studio_o_evidenza", "piano_di_sfruttamento", "documento_interno", "altro"}
FONTI = {"call_o_topic", "proposta"}
LISTS = ("attesi_call", "percorsi", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
READ_KEYS = {"testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
ATTESO_KEYS = {"id", "tipo", "descrizione"} | READ_KEYS
CONTENT = ("descrizione", "risultato", "destinatari")
PERCORSO_KEYS = {"id", "dimensione", "attesi_ids"} | set(CONTENT) | READ_KEYS
ATTESI_STATUSES = {"VERIFICATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "NON_APPLICABILE"}
CLOSED = ("VERIFICATO", "DICHIARATO", "NON_APPLICABILE")
EXTRA_KEY_PARTS = ("quantificaz", "eccellenz", "ambizion", "beneficio_stimat", "moltiplicator", "portata", "valore_impatt",
                   "scala_impatt", "stima")
IMPACT = [
    r"\bimpatt\w+\s+(?:\w+\s+)?(?:significativ|elevat|rilevant|notevol|considerevol|limitat|trascurabil|sostanzial|"
    r"important|alt[oi]\b|bass[oi]\b|fort[ei]\b|debol|ampi|vast|enorm|trasformativ|sistemic|rivoluzionari|dirompent)\w*",
    r"\b(?:quantificazion\w+|misura|entità|valore)\s+(?:dell'|degli|del|dei|delle)\s*(?:impatt|benefic|effett)\w*\s+"
    r"(?:è|sarà|pari|stimat|previst)",
    r"\b(?:proposta|progetto|risultat\w+|percors\w+)\s+(?:è\s+|risulta\s+|appare\s+)?(?:molto\s+)?(?:ambizios|eccellent|"
    r"innovativ|all'avanguardia|di\s+eccellenza|oltre\s+lo\s+stato\s+dell'arte)\w*",
]
EXTRA_MERIT = IMPACT + vc.QUALITY_JUDGEMENT + vc.CAUSAL_CLAIM + vc.PROMISE
CONTENT_PATH_RE = re.compile(r"^/(?:percorsi\[\d+\]/(?:" + "|".join(CONTENT) + r")|attesi_call\[\d+\]/descrizione)$")


def lenient(path):
    """Valori dei fatti e contenuti come detti o letti (i numeri li controlla check_as_said/as_written)."""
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

    # Outcome e impatti attesi: solo letti nella call o nel topic incollati.
    open_a, targets, attesi = vc.check_register(
        doc["attesi_call"], errs, label="atteso", keys=ATTESO_KEYS, by_id=by_id, docs=docs, enums={"tipo": TIPI_ATTESI},
        as_written=("descrizione",), allowed=ATTESI_STATUSES, read_only=True)
    for i, a in enumerate(doc["attesi_call"], 1):
        if isinstance(a, dict) and a.get("examined") is True and a.get("status") != "CONFLITTO_FONTI" and not any(
                by_id.get(x, {}).get("categoria") == "call_o_topic" and by_id[x].get("examined") is True
                for x in a.get("fonti_ids") or [] if isinstance(x, str)):
            errs.append(f"atteso {i}: outcome e impatti attesi si leggono nella call o nel topic incollati (fonti_ids con "
                        "una fonte call_o_topic esaminata), mai a memoria")
    open_p, t_p, percorsi = vc.check_register(
        doc["percorsi"], errs, label="percorso", keys=PERCORSO_KEYS, by_id=by_id, docs=docs,
        enums={"dimensione": set(DIMENSIONI)}, optional_text=CONTENT[1:], as_written=CONTENT, as_said=CONTENT,
        null_when_unresolved=CONTENT[1:], closed=CLOSED, proposta=CONTENT)
    dup = set(attesi) & set(percorsi)
    if dup:
        errs.append("id ripetuti fra attesi e percorsi: " + ", ".join(sorted(dup)))
    for i, p in enumerate(doc["percorsi"], 1):
        if isinstance(p, dict):
            vc.check_ids(p.get("attesi_ids"), attesi, f"percorso {i}", errs, "attesi_ids")
    targets.update(t_p)
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("percorsi",))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    present = {p.get("dimensione") for p in doc["percorsi"] if isinstance(p, dict)}
    missing = [d for d in DIMENSIONI if d not in present]
    if missing and not (blocked_data or blocked_fonti):
        errs.append("percorsi: la scheda operativa presenta un percorso per dimensione (dichiarato, letto, casella PROPOSTA o "
                    "NON_APPLICABILE); mancano: " + ", ".join(missing))
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id,
                     registers=("attesi_call", "percorsi"), open_items=open_a or open_p,
                     open_reason="caselle PROPOSTA da compilare, percorsi o attesi da confermare, non verificabili o in "
                                 "conflitto",
                     ask_text=False, extra_blockers=() if doc["percorsi"] else ("nessun percorso d'impatto",))
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_impact_assessment.py", validate))
