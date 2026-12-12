#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-closure-manager (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_closure_manager.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto, beneficiario) e l'evento di chiusura come dichiarato o letto, il registro degli obblighi di chiusura, del saldo
e dopo la chiusura (rapporto finale, pagamento del saldo, conservazione dei documenti, controlli e audit, sfruttamento e
diffusione, comunicazione, restituzioni) SOLO letti in un testo incollato ed esaminato con parole e punto, o dichiarati
dall'utente (aperti), il periodo o termine SOLO come letto (i suoi numeri compaiono nel testo letto: nessuna data di
conservazione calcolata), documenti, fonti da consultare per categoria, domande, rinvii e rifiuti, l'esito determinato
dalle regole e, in modo euristico, l'assenza di importi del saldo calcolati, di date di fine calcolate, di stime del
rischio di recupero, di chiusure dichiarate dalla skill, di previsioni e di azioni date per fatte. NON verifica che il
registro comprenda tutti gli obblighi e NON verifica che le fonti dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-closure-manager"
FATTI = ("progetto", "beneficiario", "evento_di_chiusura")
ESSENZIALI = ("progetto", "beneficiario")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
TIPI = {"rapporto_finale", "pagamento_del_saldo", "conservazione_documenti", "controlli_e_audit",
        "sfruttamento_e_diffusione", "comunicazione_e_visibilita", "restituzione_o_recupero", "altro"}
DOC_CATEGORIE = {"rapporto_finale", "comunicazione_agenzia_o_autorita", "estratto_portale", "documento_interno", "altro"}
FONTI = vc.FONTI_GA
LISTS = ("obblighi", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
OB_KEYS = {"id", "tipo_obbligo", "descrizione", "testo_letto", "riferimento_fonte", "periodo", "fonti_ids",
           "documenti_ids"} | vc.META
EXTRA_KEY_PARTS = ("rischio", "importo_saldo", "saldo_calcol", "saldo_previst", "data_fine", "fine_periodo",
                   "fine_conservazione", "scadenza_obbligo", "liberat", "svincol", "chiusura_document")
# La skill non dichiara chiuso il progetto (la chiusura si legge in una comunicazione o si dichiara).
CLOSURE_CLAIM = [
    r"\b(?:progetto|grant\s+agreement|azione|convenzione)\s+(?:è\s+|risulta\s+)?(?:ormai\s+|formalmente\s+|"
    r"definitivamente\s+)?(?:chius[oa]|conclus[oa])\b",
    r"\bchiusura\s+(?:documentata|completata|avvenuta|perfezionata|parziale)\b",
]
EXTRA_MERIT = (vc.RISK_ESTIMATE + vc.SPEND_DECIDED + vc.COST_DECIDED + vc.TIME_FORECAST + vc.ACTION_CLAIM + vc.PROMISE
               + CLOSURE_CLAIM)
# Data di fine di un obbligo ricavata dalla skill («la conservazione cessa il…», «fino al 2033»): ammessa solo nel
# periodo come letto, nel valore di un fatto e nelle parole citate.
END_DATE_RE = re.compile(r"\b(?:cessa|cesserà|termina|terminerà|scade|scadrà|si\s+estingue|si\s+estinguerà|finisce|finirà|"
                         r"decade|decadrà)\s+(?:il|nel|al|a)\s+\d|\bfino\s+al(?:l')?\s*\d|\b(?:liber[io]|svincolat\w+)\s+"
                         r"(?:dal|dai|dall')\s*\w+\s+(?:dal|nel|al)\s+\d", re.I)


def lenient(path):
    """Valori dei fatti e periodo dell'obbligo come scritto (anche con anni, mesi o giorni)."""
    return vc.is_value_path(path) or path.endswith("/periodo")


def end_date_check(path, s):
    if lenient(path):
        return None
    if END_DATE_RE.search(vc.strip_user_quotes(s)):
        return (f"data di fine di un obbligo ricavata dalla skill in {path}: il periodo si riporta come scritto nel campo "
                f"periodo, mai convertito in una data: '{s[:60]}'")
    return None


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, lenient=lenient,
                              extra_text_checks=(end_date_check,))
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
        doc["obblighi"], errs, label="obbligo", keys=OB_KEYS, by_id=by_id, docs=docs, enums={"tipo_obbligo": TIPI},
        optional_text=("periodo",), as_written=("periodo",), null_when_unresolved=("periodo",),
        read_only_fields=("periodo",))
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("obblighi",))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    if vc.examined_categories(by_id) and not doc["obblighi"]:
        errs.append("obblighi: un testo è incollato ed esaminato: il registro riporta almeno un obbligo letto (o dichiara "
                    "NON_APPLICABILE la fonte che non ne contiene)")
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id, registers=("obblighi",),
                     open_items=open_items, open_reason="obblighi dichiarati e non letti, da confermare o in conflitto",
                     primary="grant_agreement",
                     extra_blockers=() if doc["obblighi"] else ("nessun obbligo letto o dichiarato",))
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_closure_manager.py", validate))
