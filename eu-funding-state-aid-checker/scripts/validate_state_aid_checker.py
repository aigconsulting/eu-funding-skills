#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-state-aid-checker (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_state_aid_checker.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(misura, beneficiario) e gli altri fatti dello screening (attività economica, gruppo di imprese, costi previsti) come
dichiarati o letti, le regole del regime SOLO lette nei testi incollati ed esaminati (avviso o bando, decisione o testo
del regime, normativa sugli aiuti richiamata, registro degli aiuti), il registro degli aiuti ricevuti con ente, regime
indicato, data e importo come dichiarati o letti (in una voce letta i numeri compaiono nel testo letto), le operazioni
aritmetiche SOLO su importi dichiarati o letti, ricalcolate e mostrate come tali, documenti, fonti da consultare per
categoria, domande, rinvii e rifiuti, l'esito determinato dalle regole e, in modo euristico, l'assenza di
qualificazioni («è/non è aiuto di Stato», regime applicabile), di massimali o intensità a memoria, di confronti con
massimali o soglie, di calcoli del residuo, di periodi di riferimento calcolati e di conclusioni sul cumulo. NON valuta
la misura e NON verifica che i testi dicano quanto riportato.
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-state-aid-checker"
FATTI = ("misura", "beneficiario", "attivita_economica", "gruppo", "costi_previsti")
ESSENZIALI = ("misura", "beneficiario")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
TEMI = {"regime_di_aiuto", "intensita_e_massimali", "cumulo", "impresa_unica_e_gruppo", "dichiarazioni_e_registro",
        "altro"}
UNITA = {"euro", "altro"}
RULE_STATUSES = {"VERIFICATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "NON_APPLICABILE"}
DOC_CATEGORIE = {"atto_di_concessione", "dichiarazione_aiuti_ricevuti", "documento_interno", "altro"}
FONTI = {"avviso_o_bando", "decisione_o_regime", "normativa_aiuti", "registro_aiuti"}
PRIMARY = "avviso_o_bando"
LISTS = ("regole", "aiuti_ricevuti", "aritmetica", "documenti", "fonti_da_consultare", "questions", "rinvii",
         "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
RULE_KEYS = {"id", "tema", "descrizione", "testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
AID_KEYS = {"id", "descrizione", "ente_concedente", "regime_indicato", "data_concessione", "importo", "numero", "unita",
            "testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
AS_WRITTEN = ("regime_indicato", "data_concessione", "importo")
EXTRA_KEY_PARTS = ("esl", "equivalente", "cumulabil", "compatibil", "intensita", "impresa_unica", "notific",
                   "esito_screening", "aiuto_di_stato", "disponibil", "capienz")
# Nessuna qualificazione dell'aiuto né del regime (in parte già nelle formule comuni), nessun massimale o intensità
# confrontati, nessun residuo, nessun periodo di riferimento calcolato, nessuna conclusione sul cumulo.
STATE_AID_CONCLUSION = [
    r"\bcumul\w+\s+(?:\w+\s+){0,2}?(?:è\s+|risulta\s+|sarebbe\s+)?(?:non\s+)?(?:consentit|ammess|vietat|possibil|esclus|"
    r"permess|compatibil)\w*",
    r"\b(?:potete|puoi|si\s+può|possono|può|possiamo|non\s+potete)\s+(?:\w+\s+)?cumular\w*",
    r"\bresidu\w+\b|\bcapienz\w+\b|\bmargine\s+(?:disponibil\w+|residu\w+)",
    r"\b(?:sotto|sopra|entro|oltre|nel\s+rispetto\s+del(?:la|l')?|al\s+di\s+(?:sotto|sopra)\s+del(?:la|l')?)\s+"
    r"(?:il\s+|la\s+|i\s+|le\s+)?(?:massimal\w+|plafond|sogli\w+|tetto|limit\w+|intensità)",
    r"\b(?:supera\w*|rientra\w*|resta\w*|sfora\w*|eccede\w*)\s+(?:nel\s+|nella\s+|nei\s+|il\s+|la\s+|i\s+)?"
    r"(?:massimal\w+|plafond|sogli\w+|tetto|limit\w+)",
    # il nome del tema («confronto con massimali») resta ammesso nei motivi: qui le forme verbali
    r"\b(?:rispetto\s+al?|confrontat\w+\s+con|confrontand\w+\s+con|a\s+fronte\s+del)\s+(?:il\s+|la\s+)?(?:massimal\w+|plafond|sogli\w+|tetto|"
    r"limit\w+)",
    r"\baiut\w+\s+(?:\w+\s+)?(?:è\s+|risulta\s+|sarebbe\s+)?(?:compatibil|incompatibil|illegal|illegittim|esent|"
    r"notificabil|da\s+notificare)\w*",
    r"\b(?:costituisc\w+|costituite|costituiamo|formate|formiamo|formano|forma|sono|è|siete|siamo)\s+(?:un'\s*|una\s+)?impresa\s+unica",
    r"\bultim\w+\s+(?:\d+|due|tre|quattro|cinque)\s+(?:esercizi\w*|anni)",
    r"\b(?:esl|equivalente\s+sovvenzione\s+lord\w+)\s+(?:\w+\s+)?(?:calcolat|stimat|pari|ricalcolat)\w*",
]
EXTRA_MERIT = STATE_AID_CONCLUSION + vc.LEGAL_READING + vc.COST_DECIDED + vc.PROMISE


def lenient(path):
    """Valori dei fatti; regime, data e importo dell'aiuto e ente concedente come dichiarati o letti."""
    return vc.is_value_path(path) or path.endswith(("/importo", "/unita", "/regime_indicato", "/data_concessione",
                                                    "/ente_concedente"))


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, lenient=lenient)
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.EU_SKILLS if skills is None else set(skills)) - {SELF}
    for k in FATTI:
        if not vc.check_fact(doc[k], k, errs, identity=(k == "misura")):
            return errs
    st = {k: doc[k].get("status") for k in FATTI}
    by_id = vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)
    docs = vc.doc_index(doc["documenti"])

    open_r, targets, _ = vc.check_register(
        doc["regole"], errs, label="regola", keys=RULE_KEYS, by_id=by_id, docs=docs, enums={"tema": TEMI},
        allowed=RULE_STATUSES, read_only=True)

    # Aiuti ricevuti: come dichiarati (aperti finché non si leggono nel registro o nell'atto) o letti.
    open_a, t_a, aiuti = vc.check_register(
        doc["aiuti_ricevuti"], errs, label="aiuto", keys=AID_KEYS, by_id=by_id, docs=docs,
        optional_text=("ente_concedente",) + AS_WRITTEN, as_written=AS_WRITTEN,
        null_when_unresolved=AS_WRITTEN + ("numero", "unita"))
    targets.update(t_a)
    for i, a in enumerate(doc["aiuti_ricevuti"], 1):
        if not isinstance(a, dict):
            continue
        lab = f"aiuto {i}"
        if a.get("importo") is None and (a.get("numero") is not None or a.get("unita") is not None):
            errs.append(f"{lab}: importo null: numero e unita null")
        if a.get("importo") is not None and a.get("unita") not in UNITA:
            errs.append(f"{lab}: unita '{a.get('unita')}' non ammessa (ammesse: {', '.join(sorted(UNITA))})")
        vc.check_number_as_written(a, lab, errs, text_field="importo")
    vc.check_aritmetica_dichiarata(doc["aritmetica"], aiuti, errs, homogeneous="unita")

    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("aiuti_ricevuti",))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    if PRIMARY in vc.examined_categories(by_id) and not doc["regole"]:
        errs.append("regole: l'avviso o bando è incollato ed esaminato: la scheda riporta almeno una regola letta sul "
                    "regime (o dichiara NON_APPLICABILE la fonte che non ne contiene)")
    extra = [] if doc["aiuti_ricevuti"] else ["registro degli aiuti ricevuti vuoto (nessun aiuto dichiarato o letto)"]
    blocked = vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id,
                               registers=("regole", "aiuti_ricevuti"), open_items=open_r or open_a,
                               open_reason="regole da confermare o in conflitto, aiuti dichiarati e non letti nel registro "
                                           "o in un atto fornito",
                               primary=PRIMARY, extra_blockers=extra)
    if blocked and doc["aritmetica"]:
        errs.append("aritmetica: nessuna operazione in una scheda bloccata")
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_state_aid_checker.py", validate))
