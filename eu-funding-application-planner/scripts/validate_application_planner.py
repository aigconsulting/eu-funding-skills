#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-application-planner (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_application_planner.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(opportunità, organizzazione), gli elementi da preparare (sezioni della proposta, moduli, allegati, dichiarazioni, firme,
registrazioni, budget) SOLO come letti nei testi incollati (call o avviso, modello della proposta, guida del portale o del
programma) con la condizione come scritta, oppure dichiarati dall'utente (aperti finché non si leggono), i termini come
scritti o dichiarati (mai calcolati né ricavati a ritroso; un termine interno solo se dichiarato), documenti, fonti da
consultare per categoria, domande, rinvii e rifiuti, l'esito determinato dalle regole e, in modo euristico, l'assenza di
cronoprogrammi derivati, di requisiti di formato a memoria, di conclusioni sulla prontezza della domanda e di promesse.
NON verifica che l'elenco sia completo né che i testi dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-application-planner"
FATTI = ("opportunita", "organizzazione")
ESSENZIALI = ("opportunita", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
TIPI = {"sezione_della_proposta", "modulo_amministrativo", "allegato", "dichiarazione", "firma", "registrazione_o_accesso",
        "budget", "altro"}
TIPI_TERMINE = {"termine_della_call", "termine_interno_dichiarato"}
DOC_CATEGORIE = {"comunicazione_ente", "documento_interno", "altro"}
FONTI = {"call_o_avviso", "modello_della_proposta", "guida_del_portale_o_del_programma"}
LISTS = ("elementi", "termini", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
READ_KEYS = {"testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
EL_KEYS = {"id", "tipo", "descrizione", "condizione_come_scritta"} | READ_KEYS
TERM_KEYS = {"id", "tipo_termine", "descrizione", "termine_come_scritto", "elementi_ids"} | READ_KEYS
EXTRA_KEY_PARTS = ("cronoprogramm", "calendario", "data_intern", "data_suggerit", "data_consigliat", "data_propost",
                   "giorni_prima", "settimane_prima", "ritroso", "pront", "complet", "responsabil")
PLANNER = [
    r"\b(?:sempre|di\s+norma|in\s+genere|generalmente|tipicamente|di\s+solito)\s+(?:è\s+|sono\s+)?(?:richiest|obbligatori|"
    r"necessari|previst)\w*",
    r"\b(?:requisit\w+|allegat\w+|modul\w+|document\w+)\s+(?:standard|tipic\w+|abitual\w+|usual\w+|consuet\w+)\b",
]
EXTRA_MERIT = (PLANNER + vc.READINESS_CLAIM + vc.FORMAT_MEMORY + vc.BACKWARD_SCHEDULE + vc.CALL_STATUS_CLAIM + vc.PROMISE
               + vc.OUTCOME_FORECAST)
LENIENT_RE = re.compile(r"^/(?:elementi\[\d+\]/condizione_come_scritta|termini\[\d+\]/termine_come_scritto)$")


def lenient(path):
    """Valori dei fatti; condizione come scritta dell'elemento e termine come scritto o detto."""
    return vc.is_value_path(path) or LENIENT_RE.match(path) is not None


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, lenient=lenient,
                              extra_text_checks=[vc.check_person_titles])
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.EU_SKILLS if skills is None else set(skills)) - {SELF}
    for k in FATTI:
        if not vc.check_fact(doc[k], k, errs, identity=(k == "opportunita")):
            return errs
    st = {k: doc[k].get("status") for k in FATTI}
    by_id = vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)
    docs = vc.doc_index(doc["documenti"])

    # Elementi da preparare: letti nei testi incollati (con la condizione come scritta) o dichiarati (aperti).
    open_e, targets, elementi = vc.check_register(
        doc["elementi"], errs, label="elemento", keys=EL_KEYS, by_id=by_id, docs=docs, enums={"tipo": TIPI},
        required_text=("descrizione",), optional_text=("condizione_come_scritta",),
        as_written=("descrizione", "condizione_come_scritta"), as_said=("descrizione",),
        null_when_unresolved=("condizione_come_scritta",), read_only_fields=("condizione_come_scritta",),
        closed=("VERIFICATO", "NON_APPLICABILE"), conflict_form=True)
    for i, e in enumerate(doc["elementi"], 1):
        if isinstance(e, dict) and e.get("examined") is True and e.get("status") != "CONFLITTO_FONTI" and not any(
                by_id.get(x, {}).get("examined") is True for x in e.get("fonti_ids") or [] if isinstance(x, str)):
            errs.append(f"elemento {i}: un elemento della domanda si legge nei testi della call, del modello o della guida "
                        "incollati (fonti_ids con una fonte esaminata), non in un documento dell'utente")

    # Termini: come scritti nel testo letto o come dichiarati; mai calcolati, mai ricavati a ritroso.
    open_t, t_t, _ = vc.check_register(
        doc["termini"], errs, label="termine", keys=TERM_KEYS, by_id=by_id, docs=docs, enums={"tipo_termine": TIPI_TERMINE},
        required_text=("descrizione",), optional_text=("termine_come_scritto",),
        as_written=("descrizione", "termine_come_scritto"), as_said=("descrizione", "termine_come_scritto"),
        null_when_unresolved=("termine_come_scritto",), closed=("VERIFICATO", "NON_APPLICABILE"), conflict_form=True)
    for i, t in enumerate(doc["termini"], 1):
        if not isinstance(t, dict):
            continue
        vc.check_ids(t.get("elementi_ids"), elementi, f"termine {i}", errs, "elementi_ids")
        if t.get("tipo_termine") == "termine_interno_dichiarato":
            if t.get("status") != "DICHIARATO":
                errs.append(f"termine {i}: un termine interno è solo quello fissato dall'utente (DICHIARATO con la sua "
                            "citazione): la skill non propone date interne né le ricava a ritroso")
            elif isinstance(t.get("id"), str):
                t_t[t["id"]] = "DICHIARATO_INTERNO"
        elif t.get("status") in vc.KNOWN and vc.is_placeholder(t.get("termine_come_scritto")):
            errs.append(f"termine {i}: termine_come_scritto reale richiesto (la data e l'ora come scritte o dette)")
    interni_chiusi = any(v == "DICHIARATO_INTERNO" for v in t_t.values())
    open_t = any(isinstance(t, dict) and t.get("status") not in ("VERIFICATO", "NON_APPLICABILE")
                 and not (t.get("tipo_termine") == "termine_interno_dichiarato" and t.get("status") == "DICHIARATO")
                 for t in doc["termini"])
    targets.update({k: ("DICHIARATO" if v == "DICHIARATO_INTERNO" else v) for k, v in t_t.items()})
    closed_ids = tuple(k for k, v in t_t.items() if v == "DICHIARATO_INTERNO") if interni_chiusi else ()
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("elementi",),
                       closed=closed_ids)
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    if vc.examined_categories(by_id) and not doc["elementi"] and not (blocked_data or blocked_fonti):
        errs.append("elementi: un testo della call, del modello o della guida è incollato ed esaminato: la scheda riporta "
                    "almeno un elemento letto (o l'utente dichiara NON_APPLICABILE la fonte)")
    extra = [] if doc["elementi"] else ["nessun elemento letto o dichiarato"]
    vc.outcome_rules(doc, errs, subject_scope=True,
                     facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id,
                     registers=("elementi", "termini"), open_items=open_e or open_t,
                     open_reason="elementi o termini dichiarati e non letti, da confermare o in conflitto",
                     extra_blockers=extra)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_application_planner.py", validate))
