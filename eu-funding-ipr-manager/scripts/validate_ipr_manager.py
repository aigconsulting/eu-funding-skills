#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-ipr-manager (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_ipr_manager.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto, organizzazione), le regole su titolarità, background, diritti di accesso, sfruttamento e protezione SOLO
lette nei testi incollati ed esaminati (Grant Agreement, consortium agreement, linee guida del programma), il registro di
background e risultati con titolari e condizioni di accesso come dichiarati o letti (aperti finché non si leggono in un
testo fornito; in una voce letta i numeri compaiono nel testo letto), il collegamento neutro fra un asset e le regole
lette, documenti, fonti da consultare per categoria, domande, rinvii e rifiuti, l'esito determinato dalle regole e, in
modo euristico, l'assenza di interpretazioni giuridiche, di giudizi di brevettabilità, di titolarità o diritti decisi
dalla skill e di promesse. NON valuta i diritti e NON verifica che i testi dicano quanto riportato.
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-ipr-manager"
FATTI = ("progetto", "organizzazione")
ESSENZIALI = ("progetto", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
TEMI = {"titolarita_dei_risultati", "background", "diritti_di_accesso", "sfruttamento", "protezione",
        "trasferimento_e_licenze", "altro"}
TIPI = {"background", "risultato", "altro"}
RULE_STATUSES = {"VERIFICATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "NON_APPLICABILE"}
DOC_CATEGORIE = {"elenco_background", "contratto_o_licenza", "comunicazione_di_invenzione", "documento_interno", "altro"}
FONTI = {"grant_agreement", "consortium_agreement", "linee_guida_programma"}
PRIMARY = "grant_agreement"
LISTS = ("regole", "asset", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
RULE_KEYS = {"id", "tema", "descrizione", "testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
AS_WRITTEN = ("titolari", "condizioni_di_accesso")
ASSET_KEYS = {"id", "tipo", "descrizione", "regole_ids", "testo_letto", "riferimento_fonte", "fonti_ids",
              "documenti_ids"} | set(AS_WRITTEN) | vc.META
EXTRA_KEY_PARTS = ("brevettabil", "quota", "ripartizion", "valore_asset", "valutazione", "freedom_to_operate",
                   "novita", "titolarita_decis", "proprietario_effettiv")
# Nessuna interpretazione giuridica, nessun giudizio di brevettabilità, nessuna titolarità o diritto di accesso deciso
# dalla skill (la descrizione neutra di una regola letta, «diritti di accesso a titolo gratuito», non è una conclusione).
IPR_CONCLUSION = [
    r"\bbrevettabil\w+",
    r"\btitolarit\w+\s+(?:\w+\s+)?(?:spetta|spettano|spetterà|spetterebbe|va|andrebbe|è\s+di|sarebbe\s+di)\b",
    r"\b(?:spetta|spettano|spetterà|spetteranno|spetterebbe|spetterebbero)\s+(?:a|al|alla|ai|alle|all'|in\s+parti)",
    r"\b(?:comproprietà|contitolarità)\s+(?:è|sarebbe|va|risulta|spetta)\b",
    r"\bdiritt\w+\s+di\s+accesso\s+(?:\w+\s+)?(?:è|sono|risulta|risultano|sarebbe|sarebbero)\s+(?:non\s+)?(?:dovut|"
    r"garantit|concess|spettant|gratuit|esclus)\w*",
    r"\b(?:potete|puoi|si\s+può|potrete|potreste|possiamo)\s+(?:liberamente\s+|tranquillamente\s+)?(?:sfruttare|usare|"
    r"utilizzare|brevettare|pubblicare|licenziare|cedere|vendere|commercializzare)\b",
    r"\bliber\w+\s+da\s+(?:vincoli|diritti)|\blibero\s+uso\b",
    r"\b(?:viola|violano|violerebbe|violerebbero)\s+(?:il\s+|i\s+|la\s+|le\s+|un\s+|una\s+)?(?:brevett|diritt|licenz)\w*",
    r"\b(?:è|sono|resta|restano|diventa|diventano|risulta|risultano)\s+(?:di\s+)?(?:proprietà|titolarità)\s+"
    r"(?:esclusiva\s+)?(?:di|del|della|dell'|dei|delle)\b",
]
EXTRA_MERIT = IPR_CONCLUSION + vc.LEGAL_READING + vc.PROMISE


def lenient(path):
    """Valori dei fatti; titolari e condizioni di accesso come dichiarati o letti."""
    return vc.is_value_path(path) or path.endswith(tuple("/" + f for f in AS_WRITTEN))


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
    # Background e risultati: titolari e condizioni come dichiarati (aperti) o letti nel GA, nel consortium agreement o
    # in un documento fornito.
    open_a, t_a, _ = vc.check_register(
        doc["asset"], errs, label="asset", keys=ASSET_KEYS, by_id=by_id, docs=docs, enums={"tipo": TIPI},
        optional_text=AS_WRITTEN, as_written=AS_WRITTEN, null_when_unresolved=AS_WRITTEN)
    targets.update(t_a)
    for i, a in enumerate(doc["asset"], 1):
        if isinstance(a, dict):
            vc.check_ids(a.get("regole_ids"), regole, f"asset {i}", errs, "regole_ids")

    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("asset",))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    if PRIMARY in vc.examined_categories(by_id) and not doc["regole"]:
        errs.append("regole: il Grant Agreement è incollato ed esaminato: la scheda riporta almeno una regola letta su "
                    "titolarità, accesso o sfruttamento")
    extra = [] if doc["asset"] else ["nessun background o risultato dichiarato o letto"]
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id,
                     registers=("regole", "asset"), open_items=open_r or open_a,
                     open_reason="regole da confermare o in conflitto, background o risultati dichiarati e non letti in "
                                 "un testo fornito",
                     primary=PRIMARY, extra_blockers=extra)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_ipr_manager.py", validate))
