#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-sustainability-planner (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_sustainability_planner.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto, organizzazione), le misure di sostenibilità dopo il progetto (finanziaria, istituzionale, tecnica) con
risultato o bene interessato, responsabile, periodo e fonte di finanziamento SOLO come dichiarati dall'utente o letti in
un testo incollato (call o topic, proposta, lettere di impegno, delibere, piani forniti; numeri nel testo letto o nella
citazione «…» dell'utente), una misura per dimensione nella scheda operativa, caselle PROPOSTA della skill senza
contenuto, documenti, fonti da consultare per categoria, domande, rinvii e rifiuti, l'esito determinato dalle regole e,
in modo euristico, l'assenza di fonti di finanziamento future date per acquisite, di previsioni di sostenibilità, di
giudizi e di promesse. NON valuta la sostenibilità e NON verifica che i testi dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-sustainability-planner"
FATTI = ("progetto", "organizzazione")
ESSENZIALI = ("progetto", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
DIMENSIONI = ("finanziaria", "istituzionale", "tecnica")
DOC_CATEGORIE = {"lettera_di_impegno", "delibera_o_atto", "piano_finanziario_o_di_business", "documento_interno", "altro"}
FONTI = {"call_o_topic", "proposta"}
LISTS = ("misure", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
CONTENT = ("descrizione", "risultato_o_asset", "responsabile", "periodo", "fonte_di_finanziamento")
ITEM_KEYS = {"id", "dimensione", "testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | set(CONTENT) | vc.META
CLOSED = ("VERIFICATO", "DICHIARATO", "NON_APPLICABILE")
EXTRA_KEY_PARTS = ("sostenibilita_attes", "garantit", "acquisit", "autosufficien", "redditiv", "copertura", "fabbisogno_stimat")
SUST = [
    r"\b(?:finanziament\w+|fond[oi]|risors\w+|copertur\w+|contribut\w+|entrat\w+)\s+(?:\w+\s+){0,2}?(?:è\s+|sono\s+|"
    r"risulta\s+|risultano\s+)?(?:già\s+)?(?:garantit|assicurat|acquisit|cert[oaie]\b|sicur[oaie]\b)\w*",
    r"\b(?:sarà|saranno|resterà|resteranno|rimarrà|rimarranno|continuerà|continueranno)\s+(?:\w+\s+)?(?:sostenibil|"
    r"operativ|attiv|finanziat|in\s+funzione|in\s+esercizio|autosufficient)\w*",
    r"\bsostenibilità\s+(?:\w+\s+)?(?:garantit|assicurat|cert|sicur|dimostrat|raggiunt|elevat|alt[ao]\b|bass[ao]\b)\w*",
    r"\b(?:è|sono|risulta|risultano|appare|appaiono)\s+(?:finanziariamente\s+|economicamente\s+|pienamente\s+)?"
    r"(?:sostenibil|autosufficient|redditiz)\w*",
]
EXTRA_MERIT = SUST + vc.QUALITY_JUDGEMENT + vc.TIME_FORECAST + vc.PROMISE
CONTENT_PATH_RE = re.compile(r"^/misure\[\d+\]/(?:" + "|".join(CONTENT) + r")$")


def lenient(path):
    """Valori dei fatti e contenuti delle misure come detti o letti (i numeri li controlla check_as_said/as_written)."""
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

    open_items, targets, _ = vc.check_register(
        doc["misure"], errs, label="misura", keys=ITEM_KEYS, by_id=by_id, docs=docs, enums={"dimensione": set(DIMENSIONI)},
        optional_text=CONTENT[1:], as_written=CONTENT, as_said=CONTENT, null_when_unresolved=CONTENT[1:], closed=CLOSED,
        proposta=CONTENT)
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("misure",))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    present = {m.get("dimensione") for m in doc["misure"] if isinstance(m, dict)}
    missing = [d for d in DIMENSIONI if d not in present]
    if missing and not (blocked_data or blocked_fonti):
        errs.append("misure: la scheda operativa presenta una misura per dimensione (dichiarata, letta, casella PROPOSTA o "
                    "NON_APPLICABILE); mancano: " + ", ".join(missing))
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id, registers=("misure",),
                     open_items=open_items,
                     open_reason="caselle PROPOSTA da compilare, misure da confermare, non verificabili o in conflitto",
                     ask_text=False, extra_blockers=() if doc["misure"] else ("nessuna misura dichiarata o letta",))
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_sustainability_planner.py", validate))
