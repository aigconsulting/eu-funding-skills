#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-project-designer (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_project_designer.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto, organizzazione) e la call o il topic, le voci della struttura del progetto (contesto, problema, obiettivo
generale e specifici, attività, output, outcome, impatto, indicatori, rischi e assunzioni) SOLO come dichiarate
dall'utente o lette in un testo incollato ed esaminato, con caselle PROPOSTA senza contenuto solo per un componente della
struttura che non ha voci, gli indicatori con unità, baseline, target, periodo e metodo come detti o scritti (mai
proposti), i collegamenti fra voci, la struttura intera nella scheda operativa, numeri solo come scritti o detti,
documenti, fonti da consultare per categoria, domande, rinvii e rifiuti, l'esito determinato dalle regole e, in modo
euristico, l'assenza di giudizi di qualità o di coerenza, di nessi causali dati per dimostrati, di target o baseline
proposti e di promesse. NON giudica il progetto e NON verifica che i testi dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-project-designer"
FATTI = ("progetto", "organizzazione", "opportunita")
ESSENZIALI = ("progetto", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
COMPONENTI = ("contesto", "problema", "obiettivo_generale", "obiettivo_specifico", "attivita", "output", "outcome",
              "impatto", "indicatore", "rischio_o_assunzione")
# Componenti della struttura: presenti nella scheda operativa (anche come casella PROPOSTA o NON_APPLICABILE); solo per
# questi, se non hanno voci, la skill apre una casella PROPOSTA.
STRUTTURA = ("obiettivo_generale", "obiettivo_specifico", "attivita", "output", "outcome", "indicatore")
IND_FIELDS = ("unita", "baseline", "target", "periodo", "metodo_di_rilevazione")  # tutti per chiudere un indicatore
CONTENT = ("descrizione",) + IND_FIELDS
DOC_CATEGORIE = {"bozza_proposta", "studio_o_dati", "documento_interno", "altro"}
FONTI = {"call_o_topic", "modello_della_proposta"}
LISTS = ("voci", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
READ_KEYS = {"testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
VOCE_KEYS = {"id", "componente", "collegata_a"} | set(CONTENT) | READ_KEYS
CLOSED = ("VERIFICATO", "DICHIARATO", "NON_APPLICABILE")
EXTRA_KEY_PARTS = ("qualita", "coerenz", "solidit", "robustezz", "plausibil", "target_propost", "baseline_stimat",
                   "valore_atteso", "valore_suggerit", "kpi")
DESIGN = [
    r"\b(?:logica|progetto|struttura|proposta|impianto|disegno|intervento)\s+(?:d'intervento\s+|del\s+progetto\s+)?(?:è\s+|"
    r"risulta\s+|appare\s+|sembra\s+)?(?:molto\s+|ben\s+)?(?:solid|coerent|robust|costruit|convincent|credibil|plausibil|"
    r"fondat|equilibrat)\w*",
    r"\b(?:baseline|target|valor[ei])\s+(?:\w+\s+)?(?:stimat|ipotizzat|propost|suggerit|indicativ|plausibil|tipic|standard|"
    r"realistic|raggiungibil|ambizios|prudent)\w*",
    r"\b(?:sarà|saranno|verrà|verranno)\s+(?:sicuramente\s+|certamente\s+)?(?:raggiunt|superat|centrat|conseguit)\w*",
]
EXTRA_MERIT = DESIGN + vc.QUALITY_JUDGEMENT + vc.CAUSAL_CLAIM + vc.PROMISE + vc.OUTCOME_FORECAST
CONTENT_PATH_RE = re.compile(r"^/voci\[\d+\]/(?:" + "|".join(CONTENT) + r")$")


def lenient(path):
    """Valori dei fatti e contenuti delle voci come detti o letti (i numeri li controlla check_as_said/as_written)."""
    return vc.is_value_path(path) or CONTENT_PATH_RE.match(path) is not None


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

    open_v, targets, voci = vc.check_register(
        doc["voci"], errs, label="voce", keys=VOCE_KEYS, by_id=by_id, docs=docs, enums={"componente": set(COMPONENTI)},
        required_text=("descrizione",), optional_text=IND_FIELDS, as_written=CONTENT, as_said=CONTENT,
        null_when_unresolved=CONTENT, null_when_not_applicable=IND_FIELDS, closed=CLOSED, proposta=CONTENT, conflict_form=True)
    vc.check_proposta_slots(doc["voci"], errs, label="voce", field="componente", mandatory=STRUTTURA)
    vc.check_links(doc["voci"], voci, "voce", errs)
    incompleti = []
    for i, v in enumerate(doc["voci"], 1):
        if not isinstance(v, dict):
            continue
        if v.get("componente") != "indicatore":
            filled = [f for f in IND_FIELDS if v.get(f) is not None]
            if filled:
                errs.append(f"voce {i}: {', '.join(filled)} solo per un indicatore (componente 'indicatore')")
        elif v.get("status") in vc.KNOWN and any(v.get(f) is None for f in IND_FIELDS) and isinstance(v.get("id"), str):
            incompleti.append(v["id"])
    targets = {k: s for k, s in targets.items() if s != "PROPOSTA"}
    # Un indicatore dichiarato o letto con un campo null resta aperto: una domanda può chiederne il campo mancante.
    targets.update({x: "DA_CONFERMARE" for x in incompleti})
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("voci",), slots=True)
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    present = {v.get("componente") for v in doc["voci"] if isinstance(v, dict)}
    missing = [c for c in STRUTTURA if c not in present]
    if missing and not (blocked_data or blocked_fonti):
        errs.append("voci: la scheda operativa presenta la struttura intera, almeno una voce per componente della struttura "
                    "(dichiarata, letta, casella PROPOSTA o NON_APPLICABILE); mancano: " + ", ".join(missing))
    extra = []
    if incompleti:
        extra.append("indicatori senza unità, baseline, target, periodo o metodo dichiarati o letti")
    vc.outcome_rules(doc, errs, subject_scope=True,
                     facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id, registers=("voci",),
                     open_items=open_v, open_reason="caselle PROPOSTA da compilare o confermare, voci da confermare, non "
                                                    "verificabili o in conflitto", ask_text=False, extra_blockers=extra)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_project_designer.py", validate))
