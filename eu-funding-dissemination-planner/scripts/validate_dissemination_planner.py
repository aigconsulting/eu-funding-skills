#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-dissemination-planner (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_dissemination_planner.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto, organizzazione), gli obblighi di visibilità, accesso aperto e sfruttamento SOLO come letti nel Grant Agreement
o nella call incollati, le azioni di comunicazione, disseminazione e sfruttamento con pubblico, canale, periodo,
responsabile e indicatore SOLO come dichiarati dall'utente o letti in un testo incollato (numeri nel testo letto o nella
citazione «…» dell'utente), un'azione per tipo nella scheda operativa, caselle PROPOSTA della skill senza contenuto,
documenti, fonti da consultare per categoria, domande, rinvii e rifiuti, l'esito determinato dalle regole e, in modo
euristico, l'assenza di KPI inventati, di visibilità o diffusione promesse, di conclusioni sul rispetto degli obblighi e
di promesse. NON verifica che il piano rispetti gli obblighi e NON verifica che i testi dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-dissemination-planner"
FATTI = ("progetto", "organizzazione")
ESSENZIALI = ("progetto", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
TIPI = ("comunicazione", "disseminazione", "sfruttamento")
TEMI = {"visibilita_finanziamento_ue", "open_access", "sfruttamento_dei_risultati", "altro"}
DOC_CATEGORIE = {"piano_di_comunicazione_interno", "accordo_di_consorzio", "documento_interno", "altro"}
FONTI = {"call_o_topic", "grant_agreement", "proposta"}
OBBLIGHI_FONTI = {"call_o_topic", "grant_agreement"}
LISTS = ("obblighi", "azioni", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
READ_KEYS = {"testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
OBBLIGO_KEYS = {"id", "tema", "descrizione"} | READ_KEYS
CONTENT = ("descrizione", "pubblico", "canale", "periodo", "responsabile", "indicatore_dichiarato")
AZIONE_KEYS = {"id", "tipo"} | set(CONTENT) | READ_KEYS
OBBLIGO_STATUSES = {"VERIFICATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "NON_APPLICABILE"}
CLOSED = ("VERIFICATO", "DICHIARATO", "NON_APPLICABILE")
EXTRA_KEY_PARTS = ("kpi", "reach", "copertura", "visualizzazion", "conformita", "rispetto_obbligh", "impression", "audience_stimat")
DISS = [
    r"\b(?:raggiungerà|raggiungeranno|coinvolgerà|coinvolgeranno|attirerà|attireranno|sarà\s+vist\w+|"
    r"saranno\s+vist\w+)\b",
    r"\b(?:ampia|grande|elevata|massima|forte|notevole|ottima)\s+(?:visibilità|diffusione|copertura|risonanza|"
    r"partecipazione|adesione)\b",
    r"\b(?:visibilità|diffusione|partecipazione)\s+(?:\w+\s+)?(?:garantit|assicurat|cert[ao]\b|sicur[ao]\b)\w*",
    r"\bobbligh?\w*\s+(?:\w+\s+){0,3}?(?:rispettat|assolt|soddisfatt|adempiut|copert)\w*",
]
EXTRA_MERIT = DISS + vc.QUALITY_JUDGEMENT + vc.PROMISE
CONTENT_PATH_RE = re.compile(r"^/(?:azioni\[\d+\]/(?:" + "|".join(CONTENT) + r")|obblighi\[\d+\]/descrizione)$")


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

    # Obblighi: solo letti nel Grant Agreement o nella call incollati.
    open_o, targets, obblighi = vc.check_register(
        doc["obblighi"], errs, label="obbligo", keys=OBBLIGO_KEYS, by_id=by_id, docs=docs, enums={"tema": TEMI},
        as_written=("descrizione",), allowed=OBBLIGO_STATUSES, read_only=True)
    for i, o in enumerate(doc["obblighi"], 1):
        if isinstance(o, dict) and o.get("examined") is True and o.get("status") != "CONFLITTO_FONTI" and not any(
                by_id.get(x, {}).get("categoria") in OBBLIGHI_FONTI and by_id[x].get("examined") is True
                for x in o.get("fonti_ids") or [] if isinstance(x, str)):
            errs.append(f"obbligo {i}: gli obblighi di visibilità, accesso aperto e sfruttamento si leggono nel Grant "
                        "Agreement o nella call incollati (fonti_ids con una fonte grant_agreement o call_o_topic esaminata)")
    open_a, t_a, azioni = vc.check_register(
        doc["azioni"], errs, label="azione", keys=AZIONE_KEYS, by_id=by_id, docs=docs, enums={"tipo": set(TIPI)},
        optional_text=CONTENT[1:], as_written=CONTENT, as_said=CONTENT, null_when_unresolved=CONTENT[1:], closed=CLOSED,
        proposta=CONTENT)
    vc.check_proposta_slots(doc["azioni"], errs, label="azione", field="tipo", mandatory=TIPI)
    dup = set(obblighi) & set(azioni)
    if dup:
        errs.append("id ripetuti fra obblighi e azioni: " + ", ".join(sorted(dup)))
    targets.update(t_a)
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("azioni",))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    present = {a.get("tipo") for a in doc["azioni"] if isinstance(a, dict)}
    missing = [t for t in TIPI if t not in present]
    if missing and not (blocked_data or blocked_fonti):
        errs.append("azioni: la scheda operativa presenta un'azione per tipo (dichiarata, letta, casella PROPOSTA o "
                    "NON_APPLICABILE); mancano: " + ", ".join(missing))
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id,
                     registers=("obblighi", "azioni"), open_items=open_o or open_a,
                     open_reason="caselle PROPOSTA da compilare, azioni od obblighi da confermare, non verificabili o in "
                                 "conflitto",
                     ask_text=False, extra_blockers=() if doc["azioni"] else ("nessuna azione dichiarata o letta",))
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_dissemination_planner.py", validate))
