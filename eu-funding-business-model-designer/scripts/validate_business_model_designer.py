#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-business-model-designer (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_business_model_designer.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto, organizzazione), gli elementi del modello di sfruttamento o di adozione dei risultati (clienti o utenti,
proposta di valore, canali, relazioni, ricavi o coperture, costi, partner, risorse e attività chiave) SOLO come dichiarati
dall'utente o letti nei testi incollati, con il segmento e i numeri come detti o scritti, le caselle PROPOSTA senza
contenuto per gli elementi di base, documenti, fonti da consultare per categoria, domande, rinvii e rifiuti, l'esito
determinato dalle regole e, in modo euristico, l'assenza di stime di mercato, prezzo, ricavo o quota a memoria e di
giudizi di sostenibilità economica. NON valuta il modello e NON verifica che i testi dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-business-model-designer"
FATTI = ("progetto", "organizzazione")
ESSENZIALI = ("progetto", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
ELEMENTI = {"clienti_o_utenti", "proposta_di_valore", "canali", "relazioni", "ricavi_o_coperture", "costi",
            "partner_chiave", "risorse_chiave", "attivita_chiave", "altro"}
BASE = ("clienti_o_utenti", "proposta_di_valore", "ricavi_o_coperture", "costi")  # nella scheda operativa
DOC_CATEGORIE = {"piano_di_sfruttamento", "studio_o_dato_di_mercato", "lettera_di_interesse", "documento_interno", "altro"}
FONTI = {"call_o_topic", "proposta"}
LISTS = ("elementi", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
READ_KEYS = {"testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
CONTENT = ("descrizione", "segmento")
EL_KEYS = {"id", "elemento"} | set(CONTENT) | READ_KEYS
CLOSED = ("VERIFICATO", "DICHIARATO", "NON_APPLICABILE")
EXTRA_KEY_PARTS = ("dimensione_mercato", "quota_mercato", "quota_di_mercato", "prezzo_stim", "ricavi_stim", "ricavo_stim",
                   "break_even", "pareggio", "sostenibilita_economica", "redditivit", "tam", "valutazione", "esito")
BUSINESS = [
    r"\b(?:tam|sam|som)\b|\b(?:dimension\w+|valor\w+|ampiezz\w+)\s+(?:\w+\s+)?(?:del|di)\s+mercato\s+(?:\w+\s+)?(?:è|di|pari|"
    r"stimat|previst|attes|vale|\d)",
    r"\bmercat\w*\s+(?:\w+\s+){0,3}(?:stimat|previst|potenzial|indirizzabil|servibil|aggredibil)\w*|\bmercat\w*\s+(?:\w+\s+)?"
    r"(?:di|da|pari\s+a)\s+\d",
    r"\bquot\w+\s+di\s+mercato\s+(?:\w+\s+)?(?:del|di|pari|stimat|previst|attes|raggiungibil|ottenibil|\d)",
    r"\b(?:break[- ]?even|punto\s+di\s+pareggio)\b|\bpareggio\s+(?:\w+\s+)?(?:raggiunt|previst|attes|stimat|in)\w*",
    r"\b(?:prezz\w+|tariff\w+|ricav\w+|fatturat\w+|margin\w+|entrat\w+)\s+(?:\w+\s+)?(?:stimat|previst|attes|ipotizzat|"
    r"propost|suggerit|ottimal|realistic|plausibil|tipic|medi[oa]\b|di\s+mercato)\w*",
    r"\b(?:modello|business|iniziativa|progetto|attività|servizio|soluzione)\s+(?:\w+\s+)?(?:è|risulta|sarà|sarebbe|"
    r"appare)\s+(?:economicamente\s+|finanziariamente\s+)?(?:sostenibil|redditizi|profittevol|autosufficient|bancabil|"
    r"vincent|competitiv|vantaggios)\w*",
    r"\b(?:economicamente|finanziariamente)\s+(?:sostenibil|autosufficient|solid|vantaggios)\w*|\b(?:redditizi|profittevol|"
    r"bancabil)\w*",
    r"\b(?:domanda|disponibilità\s+a\s+pagare|willingness\s+to\s+pay)\s+(?:\w+\s+)?(?:validat|dimostrat|accertat|elevat|"
    r"forte|sicur|garantit|stimat)\w*",
]
EXTRA_MERIT = BUSINESS + vc.QUALITY_JUDGEMENT + vc.CAUSAL_CLAIM + vc.PROMISE
CONTENT_PATH_RE = re.compile(r"^/elementi\[\d+\]/(?:descrizione|segmento)$")


def lenient(path):
    """Valori dei fatti; descrizione e segmento degli elementi come detti o letti (numeri controllati a parte)."""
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

    open_e, targets, _ = vc.check_register(
        doc["elementi"], errs, label="elemento", keys=EL_KEYS, by_id=by_id, docs=docs, enums={"elemento": ELEMENTI},
        optional_text=("segmento",), as_written=CONTENT, as_said=CONTENT, null_when_unresolved=("segmento",),
        closed=CLOSED, proposta=CONTENT)

    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("elementi",))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    present = {e.get("elemento") for e in doc["elementi"] if isinstance(e, dict)}
    missing = [e for e in BASE if e not in present]
    if missing and not (blocked_data or blocked_fonti):
        errs.append("elementi: la scheda operativa presenta clienti o utenti, proposta di valore, ricavi o coperture e costi "
                    "(dichiarati, letti, caselle PROPOSTA da compilare o NON_APPLICABILE); mancano: " + ", ".join(missing))
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id, registers=("elementi",),
                     open_items=open_e,
                     open_reason="caselle PROPOSTA da compilare, elementi da confermare, non verificabili o in conflitto",
                     ask_text=False)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_business_model_designer.py", validate))
