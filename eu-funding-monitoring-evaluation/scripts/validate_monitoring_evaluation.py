#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-monitoring-evaluation (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_monitoring_evaluation.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto, organizzazione), gli indicatori richiesti SOLO come letti nella call o nel programma incollati ed esaminati,
gli indicatori del piano con definizione, unità, baseline, target, fonte di verifica, frequenza e responsabile SOLO come
dichiarati dall'utente o letti in un testo incollato (numeri nel testo letto o nella citazione «…» dell'utente), gli
indicatori incompleti che tengono la scheda aperta, caselle PROPOSTA della skill senza valori, collegamenti agli
indicatori richiesti, documenti, fonti da consultare per categoria, domande, rinvii e rifiuti, l'esito determinato dalle
regole e, in modo euristico, l'assenza di target o baseline proposti o giudicati dalla skill, di indicatori obbligatori a
memoria e di promesse. NON verifica che il piano copra quanto richiesto e NON verifica che i testi dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-monitoring-evaluation"
FATTI = ("progetto", "organizzazione")
ESSENZIALI = ("progetto", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
LIVELLI = {"output", "outcome", "impatto", "processo"}
DOC_CATEGORIE = {"piano_di_monitoraggio_interno", "dati_di_baseline", "documento_interno", "altro"}
FONTI = {"call_o_topic", "programma", "proposta"}
REQ_FONTI = {"call_o_topic", "programma"}  # dove si leggono gli indicatori richiesti
LISTS = ("indicatori_richiesti", "indicatori", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered",
         "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
READ_KEYS = {"testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
REQ_CONTENT = ("nome", "unita")
REQ_KEYS = {"id"} | set(REQ_CONTENT) | READ_KEYS
FIELDS = ("definizione", "unita", "baseline", "target", "fonte_di_verifica", "frequenza")  # tutti per chiudere un indicatore
CONTENT = ("nome",) + FIELDS + ("responsabile",)
IND_KEYS = {"id", "livello", "richiesti_ids"} | set(CONTENT) | READ_KEYS
REQ_STATUSES = {"VERIFICATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "NON_APPLICABILE"}
CLOSED = ("VERIFICATO", "DICHIARATO", "NON_APPLICABILE")
EXTRA_KEY_PARTS = ("target_propost", "baseline_stimat", "valore_atteso", "kpi", "raggiungibil", "obbligatori",
                   "valore_suggerit")
MEL = [
    r"\btarget\s+(?:è\s+|risulta\s+|appare\s+|sembra\s+)?(?:molto\s+|poco\s+|troppo\s+)?(?:realistic|raggiungibil|"
    r"ambizios|prudent|sfidant|irrealistic|conservativ|adeguat|inadeguat|bass|alt|ottimistic|pessimistic)\w*",
    r"\b(?:baseline|target|valor[ei])\s+(?:\w+\s+)?(?:stimat|ipotizzat|propost|suggerit|indicativ|plausibil|tipic|"
    r"standard|di\s+riferimento\s+propost)\w*",
    r"\b(?:sarà|saranno|verrà|verranno)\s+(?:sicuramente\s+|certamente\s+)?(?:raggiunt|superat|centrat|rispettat|"
    r"conseguit)\w*",
    r"\bindicator\w*\s+(?:\w+\s+)?(?:obbligatori\w*|richiest\w+)\s+(?:per|da|dal|dalla|dai|in)\s+(?:tutti|ogni|sempre|"
    r"norma|regola)\b",
]
EXTRA_MERIT = MEL + vc.QUALITY_JUDGEMENT + vc.CAUSAL_CLAIM + vc.PROMISE
CONTENT_PATH_RE = re.compile(r"^/(?:indicatori\[\d+\]/(?:" + "|".join(CONTENT) + r")|indicatori_richiesti\[\d+\]/(?:nome|unita))$")


def lenient(path):
    """Valori dei fatti e campi degli indicatori come detti o letti (i numeri li controlla check_as_said/as_written)."""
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

    # Indicatori richiesti: solo letti nella call o nel programma incollati (mai a memoria, mai dichiarati).
    open_r, targets, richiesti = vc.check_register(
        doc["indicatori_richiesti"], errs, label="indicatore richiesto", keys=REQ_KEYS, by_id=by_id, docs=docs,
        required_text=("nome",), optional_text=("unita",), as_written=REQ_CONTENT, null_when_unresolved=("unita",),
        allowed=REQ_STATUSES, read_only=True)
    for i, r in enumerate(doc["indicatori_richiesti"], 1):
        if isinstance(r, dict) and r.get("examined") is True and r.get("status") != "CONFLITTO_FONTI" and not any(
                by_id.get(x, {}).get("categoria") in REQ_FONTI and by_id[x].get("examined") is True
                for x in r.get("fonti_ids") or [] if isinstance(x, str)):
            errs.append(f"indicatore richiesto {i}: si legge nella call o nel programma incollati (fonti_ids con una fonte "
                        "call_o_topic o programma esaminata): nessun indicatore obbligatorio a memoria")
    open_i, t_i, indicatori = vc.check_register(
        doc["indicatori"], errs, label="indicatore", keys=IND_KEYS, by_id=by_id, docs=docs, enums={"livello": LIVELLI},
        required_text=("nome",), optional_text=CONTENT[1:], as_written=CONTENT, as_said=CONTENT,
        null_when_unresolved=CONTENT[1:], closed=CLOSED, proposta=CONTENT)
    dup = set(richiesti) & set(indicatori)
    if dup:
        errs.append("id ripetuti fra indicatori richiesti e indicatori: " + ", ".join(sorted(dup)))
    incompleti = []
    for i, it in enumerate(doc["indicatori"], 1):
        if not isinstance(it, dict):
            continue
        vc.check_ids(it.get("richiesti_ids"), richiesti, f"indicatore {i}", errs, "richiesti_ids")
        if it.get("status") in vc.KNOWN and any(it.get(f) is None for f in FIELDS) and isinstance(it.get("id"), str):
            incompleti.append(it["id"])
    targets.update(t_i)
    # Un indicatore dichiarato o letto con un campo null resta aperto: una domanda può chiederne il campo mancante.
    targets.update({x: "DA_CONFERMARE" for x in incompleti})
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("indicatori",))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)
    extra = [] if doc["indicatori"] else ["nessun indicatore dichiarato o letto"]
    if incompleti:
        extra.append("indicatori senza definizione, unità, baseline, target, fonte di verifica o frequenza dichiarate o lette")
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id,
                     registers=("indicatori_richiesti", "indicatori"), open_items=open_r or open_i,
                     open_reason="caselle PROPOSTA da compilare, indicatori da confermare, non verificabili o in conflitto",
                     ask_text=False, extra_blockers=extra)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_monitoring_evaluation.py", validate))
