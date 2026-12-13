#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-procurement-checker (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_procurement_checker.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto, beneficiario), le regole su acquisti, subappalti e conflitti di interessi SOLO lette nei testi incollati ed
esaminati (Grant Agreement, allegati, normativa sugli appalti, guida del programma), il registro di acquisti e subappalti
con importo e procedura come dichiarati o letti (il numero compare nell'importo scritto; in una voce letta l'importo
compare nel testo letto), il collegamento neutro fra un acquisto e le regole lette, le operazioni aritmetiche SOLO su
valori dichiarati o letti, ricalcolate e mostrate come tali, documenti, fonti da consultare per categoria, domande,
rinvii e rifiuti, l'esito determinato dalle regole e, in modo euristico, l'assenza di conclusioni di conformità alle
regole sugli appalti, di soglie a memoria o confrontate, di giudizi su frazionamento o conflitti di interessi, di costi
dichiarati ammissibili e di azioni date per fatte. NON valuta le procedure e NON verifica che le fonti dicano quanto
riportato.
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-procurement-checker"
FATTI = ("progetto", "beneficiario")
ESSENZIALI = ("progetto", "beneficiario")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
TEMI = {"acquisti_di_beni_e_servizi", "subappalto", "conflitto_di_interessi", "procedura", "documentazione", "altro"}
TIPI = {"acquisto_di_beni_o_servizi", "subappalto", "altro"}
UNITA = {"euro", "altro"}
RULE_STATUSES = {"VERIFICATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "NON_APPLICABILE"}
DOC_CATEGORIE = {"contratto_o_ordine", "offerta_o_preventivo", "documento_di_procedura", "dichiarazione_di_interessi",
                 "documento_interno", "altro"}
FONTI = vc.FONTI_GA - {"amendment"} | {"normativa_appalti", "linee_guida_programma"}
PRIMARY = "grant_agreement"
LISTS = ("regole", "acquisti", "aritmetica", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered",
         "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
RULE_KEYS = {"id", "tema", "descrizione", "testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
ACQ_KEYS = {"id", "tipo", "descrizione", "procedura", "importo", "numero", "unita", "regole_ids", "testo_letto",
            "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
EXTRA_KEY_PARTS = ("legittim", "regolar", "irregolar", "frazion", "violazion", "corrett", "esito_procedura", "sopra_",
                   "sotto_", "rischio")
# Nessuna conclusione sulle regole degli appalti: soglie confrontate, procedure giudicate, frazionamento o conflitto
# di interessi accertati dalla skill (la descrizione neutra di una regola letta non è una conclusione).
PROCUREMENT_CONCLUSION = [
    r"\b(?:sotto|sopra|entro|oltre|al\s+di\s+sotto\s+della|al\s+di\s+sopra\s+della|inferior\w+\s+alla|superior\w+\s+alla)"
    r"\s+(?:la\s+|le\s+)?sogli\w+",
    r"\b(?:supera|superano|non\s+supera|non\s+superano|rientra|rientrano|resta|restano)\s+(?:nella\s+|nelle\s+|la\s+|le\s+)?"
    r"sogli\w+",
    r"\b(?:procedura|affidamento|acquisto|subappalto|scelta\s+del\s+fornitore|gara)\s+(?:è\s+|sono\s+|risulta\s+|appare\s+|"
    r"sarebbe\s+)?(?:stat[oa]\s+)?(?:corrett\w+|legittim\w+|illegittim\w+|regolar\w+|irregolar\w+|consentit\w+|"
    r"vietat\w+|ammess\w+|valid\w+|viziat\w+)\b",
    r"\bfrazionament\w+\s+(?:artificios\w+|vietat\w+|evident\w+|present\w+|accertat\w+|esclus\w+|non\s+c'è)|"
    r"\b(?:avete|hanno|ha)\s+frazionat\w+",
    r"\bconflitt\w+\s+di\s+interess\w+\s+(?:sussist\w+|present\w+|esclus\w+|assent\w+|accertat\w+|evident\w+)|"
    r"\b(?:c'è|non\s+c'è|esiste|non\s+esiste)\s+(?:un\s+|alcun\s+)?conflitt\w+",
    r"\b(?:best\s+value|miglior\s+rapporto\s+qualità[\s-]+prezzo|prezzo\s+più\s+basso)\s+(?:è\s+)?(?:rispettat\w+|garantit\w+|"
    r"ottenut\w+|assicurat\w+)",
    r"\brispett\w+\s+(?:le\s+|tutte\s+le\s+)?(?:regole|norme|procedure)\b",
]
EXTRA_MERIT = PROCUREMENT_CONCLUSION + vc.LEGAL_READING + vc.COST_DECIDED + vc.ACTION_CLAIM + vc.PROMISE


def lenient(path):
    """Valori dei fatti, importo, unità e procedura dell'acquisto come dichiarati o letti."""
    return vc.is_value_path(path) or path.endswith(("/importo", "/unita", "/procedura"))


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

    acquisti, open_a = {}, False
    for i, a in enumerate(doc["acquisti"], 1):
        lab = f"acquisto {i}"
        if not vc.keys_exact(a, ACQ_KEYS, lab, errs):
            continue
        if a.get("tipo") not in TIPI:
            errs.append(f"{lab}: tipo '{a.get('tipo')}' non ammesso (ammessi: {', '.join(sorted(TIPI))})")
        if vc.is_placeholder(a.get("descrizione")):
            errs.append(f"{lab}: descrizione reale richiesta (che cosa si acquista o si subappalta, senza giudizi)")
        for k in ("procedura", "importo", "testo_letto", "riferimento_fonte"):
            vc.opt_text(a.get(k), f"{lab}: {k}", errs)
        if a.get("importo") is None and (a.get("numero") is not None or a.get("unita") is not None):
            errs.append(f"{lab}: importo null: numero e unita null")
        if a.get("importo") is not None and a.get("unita") not in UNITA:
            errs.append(f"{lab}: unita '{a.get('unita')}' non ammessa (ammesse: {', '.join(sorted(UNITA))})")
        vc.check_meta(a, lab, errs, vc.READ_ITEM_STATUSES, True, value_needs_value=False)
        vc.check_fonti_ids(a.get("fonti_ids"), by_id, lab, errs, required=False)
        vc.check_documenti_ids(a.get("documenti_ids"), docs, lab, errs)
        vc.check_examined_basis(a, by_id, docs, lab, errs)
        vc.check_read_point(a, lab, errs)
        vc.check_number_as_written(a, lab, errs, text_field="importo")
        vc.check_as_written(a, "importo", lab, errs)
        vc.check_as_written(a, "procedura", lab, errs)
        vc.check_ids(a.get("regole_ids"), regole, lab, errs, "regole_ids")
        if a.get("status") not in ("VERIFICATO", "NON_APPLICABILE"):
            open_a = True  # un acquisto si chiude solo letto in un testo fornito (contratto, ordine, allegato)
        if isinstance(a.get("id"), str):
            acquisti[a["id"]] = a
            targets.setdefault(a["id"], a.get("status"))
    vc.unique_ids(doc["acquisti"], "acquisti", errs)
    vc.check_aritmetica_dichiarata(doc["aritmetica"], acquisti, errs, homogeneous="tipo")

    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("acquisti",))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    if PRIMARY in vc.examined_categories(by_id) and not doc["regole"]:
        errs.append("regole: il Grant Agreement è incollato ed esaminato: la scheda riporta almeno una regola letta su "
                    "acquisti, subappalti o conflitti di interessi")
    extra = [] if doc["acquisti"] else ["nessun acquisto o subappalto dichiarato o letto"]
    blocked = vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id,
                               registers=("regole", "acquisti"), open_items=open_r or open_a,
                               open_reason="regole da confermare o in conflitto, acquisti dichiarati e non letti in un documento fornito",
                               primary=PRIMARY, extra_blockers=extra)
    if blocked and doc["aritmetica"]:
        errs.append("aritmetica: nessuna operazione in una scheda bloccata")
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_procurement_checker.py", validate))
