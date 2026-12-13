#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-reporting-manager (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_reporting_manager.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto, beneficiario), i periodi di reporting con periodo e termine COME SCRITTI, i contenuti richiesti SOLO letti nei
testi incollati ed esaminati (Grant Agreement, allegati, guida del programma), il registro dei costi con importi
dichiarati o letti (il numero compare nell'importo scritto; in una voce letta l'importo compare nel testo letto), la fase
del costo come dichiarata o letta («accettato dall'agenzia» solo se letto in una comunicazione fornita), le operazioni
aritmetiche SOLO su valori dichiarati o letti, ricalcolate e mostrate come tali, documenti, fonti da consultare per
categoria, domande, rinvii e rifiuti, l'esito determinato dalle regole e, in modo euristico, l'assenza di costi
dichiarati ammissibili o accettati dalla skill, di tassi e importi a memoria, di previsioni del pagamento e di invii.
NON valuta i costi e NON verifica che le fonti o i documenti dicano quanto riportato.
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-reporting-manager"
FATTI = ("progetto", "beneficiario")
ESSENZIALI = ("progetto", "beneficiario")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
TEMI = {"relazione_tecnica", "relazione_finanziaria", "rendiconto_dei_costi", "certificato_sui_rendiconti",
        "dati_e_indicatori", "altro"}
FASI = {"budget_letto_negli_allegati", "sostenuto_dichiarato", "dichiarato_nel_rendiconto", "accettato_dall_agenzia"}
UNITA = {"euro", "altro"}
RULE_STATUSES = {"VERIFICATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "NON_APPLICABILE"}
DOC_CATEGORIE = {"giustificativo_di_costo", "rendiconto_o_report", "comunicazione_agenzia_o_autorita", "estratto_portale",
                 "documento_interno", "altro"}
FONTI = vc.FONTI_GA | {"linee_guida_programma"}
PRIMARY = "grant_agreement"
LISTS = ("periodi", "contenuti_richiesti", "costi", "aritmetica", "documenti", "fonti_da_consultare", "questions",
         "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
PER_KEYS = {"id", "descrizione", "periodo", "termine", "testo_letto", "riferimento_fonte", "fonti_ids",
            "documenti_ids"} | vc.META
CONT_KEYS = {"id", "periodo_id", "tema", "descrizione", "testo_letto", "riferimento_fonte", "fonti_ids",
             "documenti_ids"} | vc.META
COST_KEYS = {"id", "periodo_id", "categoria_di_costo", "descrizione", "fase", "importo", "numero", "unita", "testo_letto",
             "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
EXTRA_KEY_PARTS = ("rendicontabil", "riconoscibil", "rimborsabil", "saldo_previst", "saldo_atteso", "spettant", "rischio",
                   "tasso", "flat_rate", "esito_costo", "accettabil")
EXTRA_MERIT = vc.SPEND_DECIDED + vc.COST_DECIDED + vc.TIME_FORECAST + vc.ACTION_CLAIM + vc.PROMISE


def lenient(path):
    """Valori dei fatti, periodo e termine, importo e unità del costo come dichiarati o letti."""
    return vc.is_value_path(path) or path.endswith(("/periodo", "/termine", "/importo", "/unita", "/categoria_di_costo"))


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

    open_p, targets, periodi = vc.check_register(
        doc["periodi"], errs, label="periodo", keys=PER_KEYS, by_id=by_id, docs=docs,
        optional_text=("periodo", "termine"), as_written=("periodo", "termine"),
        null_when_unresolved=("periodo", "termine"))
    open_c, t2, _ = vc.check_register(
        doc["contenuti_richiesti"], errs, label="contenuto", keys=CONT_KEYS, by_id=by_id, docs=docs,
        enums={"tema": TEMI, "periodo_id": set(periodi) | {None}}, allowed=RULE_STATUSES, read_only=True)
    targets.update(t2)

    costi, open_k = {}, False
    for i, c in enumerate(doc["costi"], 1):
        lab = f"costo {i}"
        if not vc.keys_exact(c, COST_KEYS, lab, errs):
            continue
        if vc.is_placeholder(c.get("descrizione")):
            errs.append(f"{lab}: descrizione reale richiesta (che cosa è il costo, senza giudizi)")
        if c.get("fase") not in FASI:
            errs.append(f"{lab}: fase '{c.get('fase')}' non ammessa (ammesse: {', '.join(sorted(FASI))})")
        if c.get("periodo_id") is not None and c.get("periodo_id") not in periodi:
            errs.append(f"{lab}: periodo_id '{c.get('periodo_id')}' non è l'id di un periodo della scheda")
        for k in ("categoria_di_costo", "importo", "testo_letto", "riferimento_fonte"):
            vc.opt_text(c.get(k), f"{lab}: {k}", errs)
        if c.get("importo") is None:
            if c.get("unita") is not None or c.get("numero") is not None:
                errs.append(f"{lab}: importo null: numero e unita null")
            if c.get("status") in vc.KNOWN:
                errs.append(f"{lab}: costo dichiarato senza importo: MANCANTE con importo, numero e unita null e nota "
                            "che cita le parole dell'utente (il dato essenziale del costo è l'importo)")
        elif c.get("unita") not in UNITA:
            errs.append(f"{lab}: unita '{c.get('unita')}' non ammessa (ammesse: {', '.join(sorted(UNITA))})")
        vc.check_meta(c, lab, errs, vc.FACT_STATUSES, c.get("importo") is not None)
        vc.check_fonti_ids(c.get("fonti_ids"), by_id, lab, errs, required=False)
        vc.check_documenti_ids(c.get("documenti_ids"), docs, lab, errs)
        vc.check_examined_basis(c, by_id, docs, lab, errs)
        vc.check_read_point(c, lab, errs)
        vc.check_number_as_written(c, lab, errs, text_field="importo")
        vc.check_as_written(c, "importo", lab, errs)
        if c.get("fase") == "accettato_dall_agenzia":
            ente = [x for x in c.get("documenti_ids") or [] if isinstance(x, str) and docs.get(x, {}).get("categoria") ==
                    "comunicazione_agenzia_o_autorita" and docs[x].get("fornito") is True]
            if c.get("status") != "VERIFICATO" or not ente:
                errs.append(f"{lab}: fase accettato_dall_agenzia solo se letta in una comunicazione dell'agenzia o "
                            "dell'autorità fornita ed esaminata (VERIFICATO): la skill non accetta costi")
        if c.get("fase") == "budget_letto_negli_allegati" and c.get("examined") is not True and c.get("status") != "MANCANTE":
            errs.append(f"{lab}: fase budget_letto_negli_allegati solo per un importo letto negli allegati incollati")
        if c.get("status") not in vc.KNOWN:
            open_k = True
        if isinstance(c.get("id"), str):
            costi[c["id"]] = c
            targets.setdefault(c["id"], c.get("status"))
    vc.unique_ids(doc["costi"], "costi", errs)
    vc.check_aritmetica_dichiarata(doc["aritmetica"], costi, errs, homogeneous="fase")

    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("periodi", "costi"))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    read = vc.examined_categories(by_id)
    if PRIMARY in read and not (doc["periodi"] or doc["contenuti_richiesti"]):
        errs.append("periodi: il Grant Agreement è incollato ed esaminato: la scheda riporta almeno un periodo o un "
                    "contenuto richiesto letto")
    extra = [] if doc["periodi"] else ["nessun periodo di reporting letto o dichiarato"]
    blocked = vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id,
                               registers=("periodi", "contenuti_richiesti", "costi"),
                               open_items=open_p or open_c or open_k,
                               open_reason="periodi, contenuti o costi dichiarati e non letti, da confermare o in conflitto",
                               primary=PRIMARY, extra_blockers=extra)
    if blocked and doc["aritmetica"]:
        errs.append("aritmetica: nessuna operazione in una scheda bloccata")
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_reporting_manager.py", validate))
