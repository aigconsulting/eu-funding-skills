#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-grant-agreement-manager (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_grant_agreement_manager.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(grant_agreement, beneficiario), il registro delle clausole e degli obblighi del Grant Agreement e dei suoi allegati
LETTI nel testo incollato ed esaminato con parole e punto, o dichiarati dall'utente (aperti), il valore COME SCRITTO
(termine, importo, periodo: mai calcolato), documenti, fonti da consultare per categoria, domande, rinvii e rifiuti,
l'esito determinato dalle regole e, in modo euristico, l'assenza di interpretazioni giuridiche, giudizi sulle clausole,
inviti a firmare o a non firmare, firme o accettazioni date per fatte, contenuti del Model Grant Agreement scritti a
memoria e promesse di esito. NON verifica che il registro comprenda tutte le clausole e NON verifica che il testo dica
quanto riportato.
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-grant-agreement-manager"
FATTI = ("grant_agreement", "beneficiario")
ESSENZIALI = ("grant_agreement", "beneficiario")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
TIPI = {"durata_e_avvio", "budget_e_contributo", "pagamenti_e_prefinanziamento", "obblighi_di_attuazione",
        "obblighi_di_reporting", "comunicazione_e_visibilita", "conservazione_e_controlli",
        "risultati_e_proprieta_intellettuale", "etica_e_sicurezza", "responsabilita_e_garanzie",
        "modifiche_sospensione_e_risoluzione", "regola_specifica", "altro"}
DOC_CATEGORIE = {"comunicazione_agenzia_o_autorita", "consortium_agreement", "estratto_portale", "documento_interno",
                 "altro"}
FONTI = vc.FONTI_GA
PRIMARY = "grant_agreement"
LISTS = ("clausole", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
CL_KEYS = {"id", "tipo_clausola", "descrizione", "testo_letto", "riferimento_fonte", "valore", "fonti_ids",
           "documenti_ids"} | vc.META
EXTRA_KEY_PARTS = ("interpret", "accett", "firm", "sottoscri", "validit", "rischio", "efficaci", "vessator", "negozia",
                   "in_vigore")
# Contenuti del Model Grant Agreement o della sua versione annotata scritti a memoria («il Model Grant Agreement
# prevede…»): le clausole si leggono solo nel testo incollato.
MGA_MEMORY = [
    r"\b(?:model\s+grant\s+agreement|mga|annotated\s+grant\s+agreement|aga|modello\s+di\s+(?:convenzione|grant\s+"
    r"agreement))\b[^.;]{0,40}\b(?:prevede|prevedono|stabilisce|dispone|dice|richiede|impone|fissa)\b",
]
# Firma ed entrata in vigore non si inferiscono; nessun invito a firmare o a non firmare.
SIGNATURE = [
    r"\b(?:grant\s+agreement|accordo|convenzione|ga|amendment)\s+(?:è|risulta)\s+(?:stat[oa]\s+|già\s+)?(?:firmat\w+|"
    r"sottoscritt\w+|in\s+vigore|efficac\w+|perfezionat\w+)\b",
    r"\b(?:non\s+)?(?:firmate|sottoscrivete|accettate|rifiutate)\s+(?:il|l'|la|lo|subito|pure|senza|prima|comunque|"
    r"tranquillamente)\b",
    r"\b(?:è\s+meglio|meglio)\s+(?:non\s+)?(?:firmare|sottoscrivere|accettare)\b",
]
EXTRA_MERIT = vc.LEGAL_READING + vc.ACTION_CLAIM + vc.PROMISE + MGA_MEMORY + SIGNATURE


def lenient(path):
    """Valori dei fatti e valore della clausola come scritto (anche con giorni, mesi, importi o percentuali)."""
    return vc.is_value_path(path) or path.endswith("/valore")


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

    open_items, targets, _ = vc.check_register(
        doc["clausole"], errs, label="clausola", keys=CL_KEYS, by_id=by_id, docs=docs, enums={"tipo_clausola": TIPI},
        optional_text=("valore",), as_written=("valore",), null_when_unresolved=("valore",))
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc)
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    if PRIMARY in vc.examined_categories(by_id) and not doc["clausole"]:
        errs.append("clausole: il Grant Agreement è incollato ed esaminato: il registro riporta almeno una clausola letta")
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id, registers=("clausole",),
                     open_items=open_items, open_reason="clausole dichiarate e non lette, da confermare o in conflitto",
                     primary=PRIMARY, require_primary_read=True)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_grant_agreement_manager.py", validate))
