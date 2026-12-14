#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-call-finder (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_call_finder.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, il dato essenziale (oggetto
della ricerca) e l'organizzazione come dichiarati o letti, il registro delle call, dei topic e degli avvisi SOLO come
nominati dall'utente (aperti finché non si leggono) o letti nei testi incollati ed esaminati (pagina del topic o
dell'avviso, call document o work programme, rettifiche e FAQ), con stato, apertura, scadenza, budget e procedura SOLO
come scritti nel testo letto, la rettifica che diverge come CONFLITTO_FONTI, documenti, fonti da consultare per
categoria, domande, rinvii e rifiuti, l'esito determinato dalle regole e, in modo euristico, l'assenza di call, scadenze
o importi a memoria, di stati dedotti dalla data di oggi, di graduatorie o raccomandazioni e di conclusioni di
ammissibilità. NON cerca nei portali e NON verifica che i testi dicano quanto riportato.
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-call-finder"
FATTI = ("oggetto_ricerca", "organizzazione")
ESSENZIALI = ("oggetto_ricerca",)  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
LIVELLI = {"call", "topic", "avviso", "altro"}
INVITI = {"invito_a_presentare_proposte", "appalto", "premio", "strumento_finanziario", "altro", None}
DOC_CATEGORIE = {"documento_interno", "altro"}
FONTI = {"pagina_del_topic_o_avviso", "call_document_o_work_programme", "rettifiche_e_faq"}
LISTS = ("call", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
# Campi che si riportano SOLO come letti nel testo incollato (in una voce dichiarata sono null: si chiede il testo).
READ_ONLY = ("procedura", "stato_come_scritto", "apertura", "scadenza", "budget")
VALUE_FIELDS = ("tipo_di_invito", "tipo_di_azione", "descrizione") + READ_ONLY
IDENTITY = ("codice", "titolo", "programma", "call_padre")
CALL_KEYS = {"id", "livello", "testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | set(IDENTITY) \
    | set(VALUE_FIELDS) | vc.META
AS_WRITTEN = IDENTITY + ("tipo_di_azione",) + READ_ONLY + ("descrizione",)
AS_SAID = IDENTITY + ("tipo_di_azione", "descrizione")
LENIENT = IDENTITY + ("tipo_di_azione",) + READ_ONLY
EXTRA_KEY_PARTS = ("coerenz", "pertinenz", "shortlist", "adatt", "compatibil", "priorita_approfond", "motivo_scelta",
                   "esito", "monitor", "giorni", "stato_verificat", "stato_attual")
EXTRA_MERIT = vc.CHOICE_CLAIM + vc.CALL_STATUS_CLAIM + vc.TIME_FORECAST + vc.PROMISE
# `tipo_di_invito` come scritto (seconda prova cieca, Tema 7): parole che lo dicono nel testo letto o nella citazione
# dell'utente (euristico); mai dedotto dal nome o dal tipo di azione.
INVITO_TEXT = {"invito_a_presentare_proposte": r"\bcalls?\s+for\s+proposals?\b|\binvit\w+\s+a\s+presentare\b",
               "appalto": r"\btender\w*|\bprocurement\b|\bappalt\w+|\bgara\b",
               "premio": r"\bprizes?\b|\bpremi[oa]?\b",
               "strumento_finanziario": r"\bfinancial\s+instruments?\b|\bstrument\w+\s+finanziari\w*"}


def lenient(path):
    """Valori dei fatti; codice, titolo, programma, stato, date, budget e procedura della voce come scritti o detti."""
    return vc.is_value_path(path) or (path.startswith("/call[") and path.endswith(tuple("/" + f for f in LENIENT)))


def budget_memory(path, s):
    """Importi in miliardi o milioni fuori dai campi come scritti, dai campi di fonte e dalle citazioni dell'utente."""
    if lenient(path):
        return None
    t = vc.strip_user_quotes(s)
    if any(vc.re.search(rx, t, vc.re.I) for rx in vc.BUDGET_MEMORY):
        return f"importo di bilancio fuori dal campo budget come scritto (a memoria?) in {path}: '{s[:60]}'"
    return None


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, lenient=lenient,
                              extra_text_checks=[budget_memory])
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.EU_SKILLS if skills is None else set(skills)) - {SELF}
    for k in FATTI:
        if not vc.check_fact(doc[k], k, errs, identity=(k == "oggetto_ricerca")):
            return errs
    st = {k: doc[k].get("status") for k in FATTI}
    by_id = vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)
    docs = vc.doc_index(doc["documenti"])

    # Call, topic e avvisi: nominati dall'utente (aperti) o letti nei testi incollati (chiusi); mai trovati a memoria.
    open_c, targets, voci = vc.check_register(
        doc["call"], errs, label="call", keys=CALL_KEYS, by_id=by_id, docs=docs,
        enums={"livello": LIVELLI, "tipo_di_invito": INVITI}, required_text=(),
        optional_text=IDENTITY + ("tipo_di_azione",) + READ_ONLY + ("descrizione",), as_written=AS_WRITTEN,
        as_said=AS_SAID, null_when_unresolved=VALUE_FIELDS, read_only_fields=READ_ONLY, conflict_form=True)
    vc.check_concordant_date(doc["call"], by_id, "call", errs)  # seconda prova cieca UE, Tema 12
    vc.check_title_or_code(doc["call"], "call", errs)
    for i, c in enumerate(doc["call"], 1):
        rx = INVITO_TEXT.get(c.get("tipo_di_invito")) if isinstance(c, dict) else None
        if not rx or c.get("status") == "CONFLITTO_FONTI":
            continue
        said = " ".join(vc.QUOTE_RE.findall(c.get("note") or "")) if c.get("examined") is not True else ""
        text = (c.get("testo_letto") or "") + " " + said
        if not vc.re.search(rx, text, vc.re.I):
            errs.append(f"call {i}: tipo_di_invito '{c['tipo_di_invito']}' non scritto nel testo letto né detto dall'utente "
                        "(«Call for proposals», «invito a presentare proposte»…): come scritto, altrimenti null; mai dedotto "
                        "dal nome o dal tipo di azione")
    seen = {}
    for i, c in enumerate(doc["call"], 1):
        if not isinstance(c, dict):
            continue
        if c.get("examined") is True and c.get("status") != "CONFLITTO_FONTI" and not any(
                by_id.get(x, {}).get("examined") is True for x in c.get("fonti_ids") or [] if isinstance(x, str)):
            errs.append(f"call {i}: una call o un topic letti si leggono nella pagina, nel call document, nel work "
                        "programme o nella rettifica incollati (fonti_ids con una fonte esaminata), non in un documento "
                        "dell'utente")
        ident = c.get("codice") if isinstance(c.get("codice"), str) and c["codice"].strip() else c.get("titolo")
        if isinstance(ident, str) and ident.strip():
            key = (c.get("livello"), " ".join(ident.lower().split()))
            if key in seen:
                errs.append(f"call {i}: stesso livello e stesso codice o titolo della voce {seen[key]}: una call, una voce "
                            "(una rettifica che diverge è CONFLITTO_FONTI sulla voce, non una seconda voce)")
            seen.setdefault(key, i)

    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("call",))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    if vc.examined_categories(by_id) and not doc["call"] and not (blocked_data or blocked_fonti):
        errs.append("call: un testo è incollato ed esaminato: il registro riporta almeno la call, il topic o l'avviso letti "
                    "(o l'utente dichiara NON_APPLICABILE la fonte)")
    extra = [] if doc["call"] else ["registro delle call vuoto (nessuna call, topic o avviso nominati o letti)"]
    # `organizzazione` non è essenziale, ma il soggetto segue la regola comune (seconda prova cieca, Tema 1).
    vc.check_user_subject(doc, "organizzazione", errs, scope=True)
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id,
                     registers=("call",), open_items=open_c,
                     open_reason="call, topic o avvisi nominati e non letti, da confermare o in conflitto",
                     extra_blockers=extra)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_call_finder.py", validate))
