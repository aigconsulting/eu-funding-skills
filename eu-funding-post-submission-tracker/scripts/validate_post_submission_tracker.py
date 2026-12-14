#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-post-submission-tracker (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_post_submission_tracker.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(proposta presentata, organizzazione) e l'opportunità, il registro degli eventi dopo l'invio (ricevuta, comunicazioni
dell'ente, richieste di chiarimenti o integrazioni, esito comunicato, invito alla preparazione dell'accordo, risposte
dell'organizzazione) SOLO come letti nei testi incollati, con la data come scritta, oppure dichiarati dall'utente (aperti
finché non si leggono), i termini come scritti (mai calcolati né convertiti), documenti, fonti da consultare per
categoria, domande, rinvii e rifiuti, l'esito determinato dalle regole e, in modo euristico, l'assenza di previsioni di
esito o di tempi, di scadenze calcolate, di azioni eseguite o promesse e di monitoraggio. NON verifica che il registro
sia completo né che i testi dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-post-submission-tracker"
FATTI = ("proposta", "organizzazione", "opportunita")
ESSENZIALI = ("proposta", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
TIPI = {"ricevuta_di_presentazione", "comunicazione_dell_ente", "richiesta_di_chiarimenti_o_integrazioni",
        "esito_comunicato", "invito_alla_preparazione_dell_accordo", "risposta_dell_organizzazione", "altro"}
DOC_CATEGORIE = {"ricevuta", "comunicazione_ente", "risposta_dell_organizzazione", "altro"}
EVENT_DOCS = {"ricevuta", "comunicazione_ente", "risposta_dell_organizzazione"}
FONTI = {"call_o_avviso", "pagina_o_area_del_portale"}
LISTS = ("eventi", "termini", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
READ_KEYS = {"testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
EV_KEYS = {"id", "tipo_evento", "descrizione", "data_come_scritta"} | READ_KEYS
TERM_KEYS = {"id", "descrizione", "termine_come_scritto", "eventi_ids"} | READ_KEYS
EXTRA_KEY_PARTS = ("azione_", "_azione", "azioni_", "_azioni", "passi_successiv", "promemoria", "monitor", "prossim", "prevision", "attesa", "scadenza_calcolat",
                   "data_calcolat", "giorni_resid", "probabil")
TRACKER = [
    r"\b(?:nessun\w*\s+(?:novità|aggiornament\w+|comunicazion\w+)\s+(?:esist\w+|c'è|ci\s+sono)|non\s+ci\s+sono\s+novità)\b",
    r"\b(?:silenzio|nessuna\s+risposta)\s+(?:\w+\s+){0,2}?(?:equival\w+|significa|vale\s+come)\b",
    r"\b(?:controllerò|monitorerò|verificherò|ti\s+avviserò|vi\s+avviserò|ricontrollerò)\b",
]
EXTRA_MERIT = (TRACKER + vc.TIME_FORECAST + vc.ACTION_CLAIM + vc.OUTCOME_FORECAST + vc.PROMISE + vc.BACKWARD_SCHEDULE)
LENIENT_RE = re.compile(r"^/(?:eventi\[\d+\]/(?:data_come_scritta|descrizione)|termini\[\d+\]/termine_come_scritto)$")


def lenient(path):
    """Valori dei fatti; data e descrizione dell'evento come scritte; termine come scritto o detto."""
    return vc.is_value_path(path) or LENIENT_RE.match(path) is not None


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, lenient=lenient,
                              extra_text_checks=[vc.check_person_titles])
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.EU_SKILLS if skills is None else set(skills)) - {SELF}
    for k in FATTI:
        if not vc.check_fact(doc[k], k, errs, identity=(k in ("proposta", "opportunita"))):
            return errs
    st = {k: doc[k].get("status") for k in FATTI}
    by_id = vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)
    docs = vc.doc_index(doc["documenti"])

    # Eventi: letti nei testi incollati (ricevuta, comunicazioni, area del portale) o dichiarati (aperti).
    open_e, targets, eventi = vc.check_register(
        doc["eventi"], errs, label="evento", keys=EV_KEYS, by_id=by_id, docs=docs, enums={"tipo_evento": TIPI},
        required_text=("descrizione",), optional_text=("data_come_scritta",),
        as_written=("descrizione", "data_come_scritta"), as_said=("descrizione", "data_come_scritta"),
        null_when_unresolved=("data_come_scritta",), closed=("VERIFICATO", "NON_APPLICABILE"), conflict_form=True)
    # Termini: come scritti nel testo letto o come detti; mai calcolati, mai convertiti.
    open_t, t_t, _ = vc.check_register(
        doc["termini"], errs, label="termine", keys=TERM_KEYS, by_id=by_id, docs=docs, required_text=("descrizione",),
        optional_text=("termine_come_scritto",), as_written=("descrizione", "termine_come_scritto"),
        as_said=("descrizione", "termine_come_scritto"), null_when_unresolved=("termine_come_scritto",),
        closed=("VERIFICATO", "NON_APPLICABILE"), conflict_form=True)
    for i, t in enumerate(doc["termini"], 1):
        if not isinstance(t, dict):
            continue
        vc.check_ids(t.get("eventi_ids"), eventi, f"termine {i}", errs, "eventi_ids")
        if t.get("status") in vc.KNOWN and vc.is_placeholder(t.get("termine_come_scritto")):
            errs.append(f"termine {i}: termine_come_scritto reale richiesto (il termine come scritto o detto, anche relativo: "
                        "«entro 10 giorni dal ricevimento»)")
    # Seconda prova cieca UE, Tema 11: le parole con cui l'utente motiva un NON_APPLICABILE («li abbiamo già completati»)
    # stanno nella nota di quella voce e non aprono un evento dichiarato separato.
    na_quotes = [q.strip("«»").strip().casefold() for t in doc["termini"] if isinstance(t, dict)
                 and t.get("status") == "NON_APPLICABILE" for q in vc.QUOTE_RE.findall(t.get("note") or "")]
    for i, e in enumerate(doc["eventi"], 1):
        if not isinstance(e, dict) or e.get("status") != "DICHIARATO":
            continue
        for q in vc.QUOTE_RE.findall(e.get("note") or ""):
            q = q.strip("«»").strip().casefold()
            if q and any(q in n or n in q for n in na_quotes):
                errs.append(f"evento {i}: le parole citate motivano il NON_APPLICABILE di un termine: restano nella nota di "
                            "quel termine e non aprono un evento dichiarato separato")
                break
    targets.update(t_t)
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("eventi",))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    letti = [d for d in docs.values() if isinstance(d, dict) and d.get("categoria") in EVENT_DOCS and d.get("examined") is True]
    if letti and not doc["eventi"] and not (blocked_data or blocked_fonti):
        errs.append("eventi: una ricevuta, una comunicazione o una risposta è incollata ed esaminata: la scheda riporta "
                    "almeno un evento letto")
    extra = [] if doc["eventi"] else ["nessun evento letto o dichiarato"]
    vc.outcome_rules(doc, errs, subject_scope=True,
                     facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id,
                     registers=("eventi", "termini"), open_items=open_e or open_t,
                     open_reason="eventi o termini dichiarati e non letti, da confermare o in conflitto", ask_text=False,
                     extra_blockers=extra)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_post_submission_tracker.py", validate))
