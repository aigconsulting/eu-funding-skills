#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-data-management (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_data_management.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto, organizzazione), le regole sulla gestione dei dati e sull'accesso aperto SOLO lette nei testi incollati ed
esaminati (Grant Agreement, call o work programme, linee guida del programma, modello di DMP), il registro dei dataset
con tipo, formato, volume, accesso, licenza e conservazione come dichiarati o letti nel DMP fornito (in una voce letta i
numeri compaiono nel testo letto), il collegamento neutro fra un dataset e le regole lette, documenti, fonti da
consultare per categoria, domande, rinvii e rifiuti, l'esito determinato dalle regole e, in modo euristico, l'assenza
di giudizi di conformità FAIR, di obblighi di accesso aperto decisi dalla skill, di giudizi su repository, licenze o
anonimizzazione e di promesse. NON valuta il piano e NON verifica che i testi dicano quanto riportato.
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-data-management"
FATTI = ("progetto", "organizzazione")
ESSENZIALI = ("progetto", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
TEMI = {"piano_gestione_dati", "accesso_aperto_pubblicazioni", "accesso_ai_dati", "metadati_e_identificativi",
        "conservazione", "altro"}
RULE_STATUSES = {"VERIFICATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "NON_APPLICABILE"}
DOC_CATEGORIE = {"dmp_compilato", "documento_interno", "altro"}
FONTI = {"grant_agreement", "call_o_work_programme", "linee_guida_programma", "modello_dmp"}
LISTS = ("regole", "dataset", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
RULE_KEYS = {"id", "tema", "descrizione", "testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
DS_FIELDS = ("tipo", "formato", "volume", "accesso", "licenza", "conservazione")
DS_KEYS = {"id", "nome", "regole_ids", "testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | set(DS_FIELDS) | vc.META
EXTRA_KEY_PARTS = ("fair_", "obblig", "anonim", "esito_dmp", "valutazione", "repository_idone", "licenza_corrett")
# Nessun giudizio di conformità FAIR, nessun obbligo di accesso aperto deciso dalla skill, nessun giudizio su repository,
# licenze o anonimizzazione (la descrizione neutra di una regola letta non è una conclusione).
DATA_CONCLUSION = [
    r"\b(?:è|sono|risulta\w*|rend\w+|appare|appaiono)\s+(?:pienamente\s+|già\s+)?(?:non\s+)?fair\b",
    r"\bfair\s+(?:compliant|conform\w*|rispettat\w*|garantit\w*|soddisfatt\w*|assicurat\w*|ok)\b",
    r"\b(?:rispetta|rispettano|soddisfa|soddisfano)\s+(?:pienamente\s+)?(?:i\s+)?(?:principi|requisiti|criteri)\s+fair",
    r"\b(?:dataset|dati)\s+(?:\w+\s+)?(?:va|vanno|andrebbe|andrebbero)\s+(?:res[oi]\s+)?(?:apert\w+|pubblicat\w+|"
    r"depositat\w+|chius\w+|condivis\w+)",
    r"\b(?:repository|archivio)\s+(?:\w+\s+)?(?:è|risulta|appare)\s+(?:non\s+)?(?:affidabil|appropriat|sicur)\w*",
    r"\blicenz\w+\s+(?:\w+\s+)?(?:è\s+|risulta\s+)?(?:non\s+)?(?:compatibil|incompatibil|corrett|appropriat|valid)\w*",
    r"\b(?:dati|dataset)\s+(?:\w+\s+)?(?:è|sono|risulta|risultano)\s+(?:effettivamente\s+)?(?:anonim\w+|non\s+personal\w+)",
    r"\b(?:esent\w+|esclus\w+|esonerat\w+)\s+(?:dall'|dal|dalla)\s*(?:obblig\w+|accesso\s+aperto|open\s+access)",
]
EXTRA_MERIT = DATA_CONCLUSION + vc.LEGAL_READING + vc.PROMISE


def lenient(path):
    """Valori dei fatti e campi del dataset come dichiarati o letti."""
    return vc.is_value_path(path) or path.endswith(tuple("/" + f for f in DS_FIELDS))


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

    open_r, targets, regole = vc.check_register(
        doc["regole"], errs, label="regola", keys=RULE_KEYS, by_id=by_id, docs=docs, enums={"tema": TEMI},
        allowed=RULE_STATUSES, read_only=True)
    # Dataset: la dichiarazione dell'utente è la fonte della voce (è il suo piano: DICHIARATO la chiude).
    open_d, t_d, _ = vc.check_register(
        doc["dataset"], errs, label="dataset", keys=DS_KEYS, by_id=by_id, docs=docs, required_text=("nome",),
        optional_text=DS_FIELDS, as_written=DS_FIELDS, null_when_unresolved=DS_FIELDS,
        closed=("VERIFICATO", "DICHIARATO", "NON_APPLICABILE"))
    targets.update(t_d)
    for i, d in enumerate(doc["dataset"], 1):
        if isinstance(d, dict):
            vc.check_ids(d.get("regole_ids"), regole, f"dataset {i}", errs, "regole_ids")

    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("dataset",))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    read = vc.examined_categories(by_id) - {"modello_dmp"}
    if read and not doc["regole"]:
        errs.append("regole: un testo con le regole (Grant Agreement, call o linee guida) è incollato ed esaminato: la "
                    "scheda riporta almeno una regola letta sulla gestione dei dati (o dichiara NON_APPLICABILE la fonte "
                    "che non ne contiene)")
    extra = [] if doc["dataset"] else ["nessun dataset dichiarato o letto"]
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id,
                     registers=("regole", "dataset"), open_items=open_r or open_d,
                     open_reason="regole o dataset da confermare, non verificabili o in conflitto",
                     extra_blockers=extra)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_data_management.py", validate))
