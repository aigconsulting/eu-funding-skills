#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-eligibility-checker (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_eligibility_checker.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(opportunità, organizzazione) e il ruolo come dichiarati o letti, la matrice requisito | prova | documento o sezione |
stato: requisiti SOLO letti nei testi della call incollati ed esaminati (pagina del topic o dell'avviso, call document o
work programme, allegati generali o regole del programma, rettifiche e FAQ), con la condizione come scritta; prove come
dichiarate dall'utente (aperte), lette nei documenti forniti o caselle PROPOSTA da fornire, ciascuna collegata a un
requisito; documenti, fonti da consultare per categoria, domande, rinvii e rifiuti, l'esito determinato dalle regole e,
in modo euristico, l'assenza di conclusioni di ammissibilità o di finanziabilità, di requisiti dati per soddisfatti, di
soglie a memoria e delle etichette di esito della versione precedente. NON valuta l'ammissibilità e NON verifica che i
testi dicano quanto riportato.
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-eligibility-checker"
FATTI = ("opportunita", "organizzazione", "ruolo")
ESSENZIALI = ("opportunita", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
DIMENSIONI = {"partecipazione", "finanziabilita", "progetto", "ammissibilita_formale", "capacita_ed_esclusione", "altro"}
REQ_STATUSES = {"VERIFICATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "NON_APPLICABILE"}
DOC_CATEGORIE = {"documento_societario", "dichiarazione_o_attestazione", "documento_interno", "altro"}
FONTI = {"pagina_del_topic_o_avviso", "call_document_o_work_programme", "general_annexes_o_regole_del_programma",
         "rettifiche_e_faq"}
LISTS = ("requisiti", "prove", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
REQ_KEYS = {"id", "dimensione", "applica_a", "descrizione", "condizione_come_scritta", "testo_letto", "riferimento_fonte",
            "fonti_ids", "documenti_ids"} | vc.META
PROVA_KEYS = {"id", "requisito_id", "descrizione", "testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
EXTRA_KEY_PARTS = ("esito_dimension", "esito_prelim", "compatib", "incompatib", "rimediab", "possedut", "rispett",
                   "finanziabil", "diritto", "coerenz")
# Conclusioni di ammissibilità o di finanziabilità date dalla skill, e le etichette di esito della versione precedente.
ELIGIBILITY_CLAIM = [
    r"(?-i:\b(?:COERENTE_PRELIMINARE|COERENTE_IN_VIA_PRELIMINARE|CONDIZIONATO|INCOMPATIBILE_DOCUMENTATO|NON_SODDISFATTO|"
    r"SODDISFATTO)\b)",
    r"\b(?:potete|può|possono|puoi|potrete|potrà|potranno)\s+(?:non\s+)?(?:partecipare|candidar\w+|"
    r"presentare\s+la\s+(?:proposta|domanda)|ricevere\s+(?:il\s+|i\s+)?(?:contribut\w+|finanziament\w+|fondi))\b",
    r"\b(?:avete|ha|hanno|hai)\s+(?:diritto|titolo)\s+(?:al|a\s+ricevere|a\s+partecipare)\b",
    r"\b(?:è|sono|siete|sei|risulta|risultano)\s+(?:non\s+)?(?:finanziabil\w+|candidabil\w+|compatibil\w+|incompatibil\w+)\b",
]
EXTRA_MERIT = ELIGIBILITY_CLAIM + vc.LEGAL_READING + vc.CALL_STATUS_CLAIM + vc.PROMISE
LENIENT = ("/condizione_come_scritta", "/applica_a")


def lenient(path):
    """Valori dei fatti; condizione e destinatario del requisito come scritti; descrizione della prova come detta o letta."""
    return vc.is_value_path(path) or (path.startswith("/requisiti[") and path.endswith(LENIENT)) \
        or (path.startswith("/prove[") and path.endswith("/descrizione"))


def threshold_memory(path, s):
    """Soglie di partecipazione («almeno tre partner») fuori dalla condizione come scritta, dai campi di fonte e dalle
    citazioni dell'utente: la skill non scrive soglie a memoria."""
    if lenient(path):
        return None
    t = vc.strip_user_quotes(s)
    if any(vc.re.search(rx, t, vc.re.I) for rx in vc.THRESHOLD_MEMORY):
        return (f"soglia di partecipazione fuori dalla condizione come scritta (a memoria?) in {path}: '{s[:60]}' (la "
                "soglia si legge in testo_letto e si riporta in condizione_come_scritta)")
    return None


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, lenient=lenient,
                              extra_text_checks=[threshold_memory])
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.EU_SKILLS if skills is None else set(skills)) - {SELF}
    for k in FATTI:
        if not vc.check_fact(doc[k], k, errs, identity=(k == "opportunita")):
            return errs
    st = {k: doc[k].get("status") for k in FATTI}
    by_id = vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)
    docs = vc.doc_index(doc["documenti"])

    # Requisiti: solo letti nei testi della call (mai dichiarati, mai a memoria), condizione come scritta.
    open_r, targets, requisiti = vc.check_register(
        doc["requisiti"], errs, label="requisito", keys=REQ_KEYS, by_id=by_id, docs=docs,
        enums={"dimensione": DIMENSIONI}, required_text=("descrizione",), optional_text=("applica_a", "condizione_come_scritta"),
        as_written=("applica_a", "condizione_come_scritta", "descrizione"), null_when_unresolved=("condizione_come_scritta",),
        allowed=REQ_STATUSES, read_only=True, conflict_form=True)
    for i, r in enumerate(doc["requisiti"], 1):
        if isinstance(r, dict) and r.get("examined") is True and r.get("status") != "CONFLITTO_FONTI" and not any(
                by_id.get(x, {}).get("examined") is True for x in r.get("fonti_ids") or [] if isinstance(x, str)):
            errs.append(f"requisito {i}: un requisito si legge nei testi della call incollati (fonti_ids con una fonte "
                        "esaminata), non in un documento dell'utente")
        if isinstance(r, dict) and r.get("status") == "VERIFICATO" and vc.is_placeholder(r.get("condizione_come_scritta")):
            errs.append(f"requisito {i}: condizione_come_scritta reale richiesta in un requisito letto (le parole della "
                        "condizione come scritte nel testo)")

    # Prove: dichiarate (aperte), lette in un documento fornito, oppure caselle PROPOSTA (prova da fornire).
    open_p, t_p, prove = vc.check_register(
        doc["prove"], errs, label="prova", keys=PROVA_KEYS, by_id=by_id, docs=docs, required_text=("descrizione",),
        as_written=("descrizione",), as_said=("descrizione",), null_when_unresolved=("descrizione",),
        proposta=("descrizione",), conflict_form=True)
    targets.update({k: v for k, v in t_p.items() if v != "PROPOSTA"})
    by_req = {}
    for i, p in enumerate(doc["prove"], 1):
        if not isinstance(p, dict):
            continue
        lab = f"prova {i}"
        rid = p.get("requisito_id")
        r = requisiti.get(rid) if isinstance(rid, str) else None
        if r is None:
            errs.append(f"{lab}: requisito_id '{rid}' non è l'id di un requisito della scheda")
            continue
        if r.get("status") == "NON_APPLICABILE":
            errs.append(f"{lab}: il requisito {rid} è NON_APPLICABILE: nessuna prova collegata")
        by_req.setdefault(rid, []).append(p)
        vc.check_proposta_slot(p, lab, errs, ("descrizione",))
        if p.get("examined") is True and p.get("status") != "CONFLITTO_FONTI" and not any(
                docs.get(x, {}).get("examined") is True for x in p.get("documenti_ids") or [] if isinstance(x, str)):
            errs.append(f"{lab}: una prova letta si legge in un documento fornito dall'utente (documenti_ids con un "
                        "documento esaminato), non nel testo della call")
    for rid, rows in by_req.items():
        slots = [p for p in rows if p.get("status") == "PROPOSTA"]
        if len(slots) > 1:
            errs.append(f"prove: una sola casella PROPOSTA per il requisito {rid}")
        if slots and len(rows) > len(slots):
            errs.append(f"prove: il requisito {rid} ha già una prova dichiarata o letta: nessuna casella PROPOSTA")
    vc.unique_ids(doc["prove"], "prove", errs)

    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("requisiti", "prove"),
                       slots=True)
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    blocked_pre = bool(blocked_data or blocked_fonti)
    if vc.examined_categories(by_id) and not doc["requisiti"] and not blocked_pre:
        errs.append("requisiti: un testo della call è incollato ed esaminato: la matrice riporta almeno un requisito letto "
                    "(o l'utente dichiara NON_APPLICABILE la fonte)")
    if not blocked_pre:
        for i, r in enumerate(doc["requisiti"], 1):
            if isinstance(r, dict) and r.get("status") != "NON_APPLICABILE" and r.get("id") not in by_req:
                errs.append(f"requisito {i}: ogni requisito che si applica ha almeno una riga in prove (dichiarata, letta "
                            "in un documento fornito o casella PROPOSTA da fornire)")
    extra = [] if doc["requisiti"] else ["matrice vuota (nessun requisito letto nei testi della call)"]
    vc.outcome_rules(doc, errs, subject_scope=True,
                     facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id,
                     registers=("requisiti", "prove"), open_items=open_r or open_p,
                     open_reason="requisiti da confermare o in conflitto, prove dichiarate, da fornire o non lette",
                     extra_blockers=extra)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_eligibility_checker.py", validate))
