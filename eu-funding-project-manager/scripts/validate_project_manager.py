#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-project-manager (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_project_manager.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto, beneficiario), il registro di work package, task, deliverable e milestone LETTI nel testo incollato ed
esaminato (descrizione dell'azione, piano di progetto) con parole e punto, o dichiarati dall'utente (aperti), codice e
data prevista COME SCRITTI (mai una data calcolata da un mese di progetto), l'avanzamento come dichiarato o letto in un
documento fornito, documenti, fonti da consultare per categoria, domande, rinvii e rifiuti, l'esito determinato dalle
regole e, in modo euristico, l'assenza di giudizi sul ritardo, sulla puntualità o sulla performance dei partner, di date
convertite e di previsioni. NON verifica che il registro comprenda tutte le voci e NON verifica che i testi dicano quanto
riportato.
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-project-manager"
FATTI = ("progetto", "beneficiario")
ESSENZIALI = ("progetto", "beneficiario")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
TIPI = {"work_package", "task", "deliverable", "milestone", "altro"}
DOC_CATEGORIE = {"deliverable_o_report", "comunicazione_agenzia_o_autorita", "estratto_portale", "documento_interno",
                 "altro"}
FONTI = vc.FONTI_GA | {"piano_di_progetto"}
PRIMARY = "allegati_ga"
LISTS = ("voci", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
VOCE_KEYS = {"id", "tipo_voce", "codice", "titolo", "wp_id", "data_prevista", "avanzamento", "testo_letto",
             "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
EXTRA_KEY_PARTS = ("ritard", "anticip", "puntual", "performance", "scostament", "slittament", "giorni_di", "data_reale",
                   "data_calcol", "rischio")
# Nessun giudizio sul ritardo, sulla puntualità o sulla performance dei partner (le parole dell'utente si citano tra «…»
# nella nota di un dato DICHIARATO e non si leggono).
DELAY_JUDGEMENT = [
    r"\b(?:in|di)\s+ritardo\b|\britard\w+\s+(?:di|del|della|dei)\s+\d|\b\d+\s+(?:giorni|settimane|mesi)\s+di\s+ritardo\b",
    r"\b(?:in\s+anticipo|puntual\w+|slittat\w+|slittament\w+|fuori\s+(?:tempo|termine|scadenza)|in\s+linea\s+con\s+"
    r"(?:il\s+)?(?:piano|cronoprogramma)|on\s+track|behind\s+schedule)\b",
    r"\b(?:è|sono|risulta|risultano)\s+(?:già\s+)?(?:scadut\w+|indietro|avanti|in\s+linea)\b",
    r"\b(?:inadempient\w+|negligent\w+)\b|\bpartner\s+(?:\w+\s+){0,2}?(?:inaffidabil|affidabil|virtuos|lent|"
    r"inattiv|assent)\w*|\bperformance\s+(?:del|dei|della|delle|di)\b|\bprestazion\w+\s+(?:del|dei|della|delle)\s+"
    r"partner\b",
]
# Mese di progetto convertito in una data («il mese 18 corrisponde a…», «M18 cade il…»).
MONTH_TO_DATE = [
    r"\b(?:mese\s+\d+|m\d+)\b[^.;]{0,30}\b(?:corrispond\w+|cade|cadrà|equivale|coincide)\b",
]
EXTRA_MERIT = DELAY_JUDGEMENT + MONTH_TO_DATE + vc.TIME_FORECAST + vc.ACTION_CLAIM + vc.PROMISE


def lenient(path):
    """Valori dei fatti, codice, data prevista e valore dell'avanzamento come dichiarati o letti."""
    return vc.is_value_path(path) or path.endswith(("/codice", "/data_prevista"))


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, lenient=lenient)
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
        doc["voci"], errs, label="voce", keys=VOCE_KEYS, by_id=by_id, docs=docs, enums={"tipo_voce": TIPI},
        required_text=(), optional_text=("titolo", "codice", "data_prevista", "wp_id"),
        as_written=("codice", "data_prevista"), null_when_unresolved=("data_prevista",))
    vc.check_title_or_code(doc["voci"], "voce", errs)
    wps = {i for i, v in index.items() if v.get("tipo_voce") == "work_package"}
    for n, v in enumerate(doc["voci"], 1):
        if not isinstance(v, dict) or not isinstance(v.get("avanzamento"), dict):
            if isinstance(v, dict) and "avanzamento" in v:
                errs.append(f"voce {n}: avanzamento è un fatto con value e stato (MANCANTE se non dichiarato né letto)")
            continue
        lab = f"voce {n}, avanzamento"
        if v.get("wp_id") is not None and v.get("wp_id") not in wps:
            errs.append(f"voce {n}: wp_id '{v.get('wp_id')}' non è l'id di un work package della scheda")
        if not vc.check_fact(v["avanzamento"], lab, errs, identity=False):
            continue
        av = v["avanzamento"]
        if av.get("examined") is True and not any(docs.get(x, {}).get("fornito") is True for x in v.get("documenti_ids") or []
                                                  if isinstance(x, str)):
            errs.append(f"{lab}: avanzamento letto: documenti_ids della voce indica il documento fornito ed esaminato "
                        "(deliverable, comunicazione dell'agenzia o estratto del portale)")
        if av.get("status") not in vc.KNOWN:
            open_items = True
            if isinstance(v.get("id"), str) and av.get("status") in vc.ASKABLE:
                targets[f"{v['id']}/avanzamento"] = av.get("status")
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("voci",))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    if PRIMARY in vc.examined_categories(by_id) and not doc["voci"]:
        errs.append("voci: la descrizione dell'azione è incollata ed esaminata: il registro riporta almeno una voce letta")
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id, registers=("voci",),
                     open_items=open_items,
                     open_reason="voci dichiarate e non lette, da confermare o in conflitto, o avanzamento non noto",
                     primary=PRIMARY, extra_blockers=() if doc["voci"] else ("registro vuoto",))
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_project_manager.py", validate))
