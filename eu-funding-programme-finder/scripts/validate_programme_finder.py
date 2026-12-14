#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-programme-finder (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_programme_finder.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(obiettivo da finanziare, organizzazione) e gli altri fatti (territorio, tipo di soggetto) come dichiarati o letti, il
registro dei programmi, fondi e strumenti SOLO come nominati dall'utente (aperti finché non si leggono) o letti nei testi
incollati ed esaminati (atto del programma, work programme, pagina ufficiale), con forma del sostegno, modalità di
gestione, periodo e budget come scritti o detti, documenti, fonti da consultare per categoria, domande, rinvii e rifiuti,
l'esito determinato dalle regole e, in modo euristico, l'assenza di programmi, importi o scadenze a memoria, di
graduatorie, scelte o raccomandazioni fra programmi e di conclusioni di ammissibilità. NON valuta i programmi e NON
verifica che i testi dicano quanto riportato.
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-programme-finder"
FATTI = ("obiettivo", "organizzazione", "territorio", "tipo_di_soggetto")
ESSENZIALI = ("obiettivo", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
FORME = {"grant", "prestito", "garanzia", "equity", "premio", "appalto", "misto", None}
MODALITA = {"diretta", "concorrente", "indiretta", None}
DOC_CATEGORIE = {"documento_interno", "altro"}
FONTI = {"atto_del_programma", "work_programme_o_documento_di_attuazione", "pagina_ufficiale"}
LISTS = ("programmi", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
VALUE_FIELDS = ("forma_sostegno", "modalita_gestione", "periodo", "budget")
PROG_KEYS = {"id", "nome", "descrizione", "testo_letto", "riferimento_fonte", "fonti_ids",
             "documenti_ids"} | set(VALUE_FIELDS) | vc.META
AS_WRITTEN = ("periodo", "budget", "descrizione")
EXTRA_KEY_PARTS = ("coerenz", "pertinenz", "shortlist", "ordine", "priorita_approfond", "adatt", "compatibil",
                   "motivo_scelta", "esito")
EXTRA_MERIT = vc.CHOICE_CLAIM + vc.CALL_STATUS_CLAIM + vc.TIME_FORECAST + vc.PROMISE


def lenient(path):
    """Valori dei fatti; nome, periodo e budget del programma come scritti o detti."""
    return vc.is_value_path(path) or (path.startswith("/programmi[") and path.endswith(("/nome", "/periodo", "/budget")))


def budget_memory(path, s):
    """Importi in miliardi o milioni fuori dal campo `budget` (come scritto o detto), dai campi di fonte e dalle citazioni
    dell'utente: la skill non scrive dotazioni a memoria."""
    if lenient(path):
        return None
    t = vc.strip_user_quotes(s)
    if any(vc.re.search(rx, t, vc.re.I) for rx in vc.BUDGET_MEMORY):
        return f"importo di bilancio fuori dal campo budget come scritto o detto (a memoria?) in {path}: '{s[:60]}'"
    return None


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, lenient=lenient,
                              extra_text_checks=[budget_memory])
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.EU_SKILLS if skills is None else set(skills)) - {SELF}
    for k in FATTI:
        if not vc.check_fact(doc[k], k, errs, identity=(k == "obiettivo")):
            return errs
    st = {k: doc[k].get("status") for k in FATTI}
    by_id = vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)
    docs = vc.doc_index(doc["documenti"])

    # Programmi: nominati dall'utente (aperti) o letti nei testi incollati (chiusi); mai proposti dalla skill a memoria.
    open_p, targets, programmi = vc.check_register(
        doc["programmi"], errs, label="programma", keys=PROG_KEYS, by_id=by_id, docs=docs,
        enums={"forma_sostegno": FORME, "modalita_gestione": MODALITA}, required_text=("nome",),
        optional_text=("periodo", "budget", "descrizione"), as_written=AS_WRITTEN, as_said=AS_WRITTEN,
        null_when_unresolved=VALUE_FIELDS, conflict_form=True)
    vc.check_concordant_date(doc["programmi"], by_id, "programma", errs)  # seconda prova cieca UE, Tema 12
    seen = {}
    for i, p in enumerate(doc["programmi"], 1):
        if not isinstance(p, dict):
            continue
        if p.get("examined") is True and p.get("status") != "CONFLITTO_FONTI" and not any(
                by_id.get(x, {}).get("examined") is True for x in p.get("fonti_ids") or [] if isinstance(x, str)):
            errs.append(f"programma {i}: un programma letto si legge nell'atto, nel work programme o nella pagina ufficiale "
                        "incollati (fonti_ids con una fonte esaminata), non in un documento dell'utente")
        if isinstance(p.get("nome"), str) and p["nome"].strip():
            key = " ".join(p["nome"].lower().split())
            if key in seen:
                errs.append(f"programma {i}: stesso nome del programma {seen[key]}: un programma, una voce (le altre fonti "
                            "in fonti_ids e i punti in source_ref)")
            seen.setdefault(key, i)

    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("programmi",))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    if vc.examined_categories(by_id) and not doc["programmi"] and not (blocked_data or blocked_fonti):
        errs.append("programmi: un testo è incollato ed esaminato: il registro riporta almeno il programma letto (o l'utente "
                    "dichiara NON_APPLICABILE la fonte)")
    extra = [] if doc["programmi"] else ["registro dei programmi vuoto (nessun programma nominato o letto)"]
    vc.outcome_rules(doc, errs, subject_scope=True,
                     facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id,
                     registers=("programmi",), open_items=open_p,
                     open_reason="programmi nominati e non letti, da confermare o in conflitto", extra_blockers=extra)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_programme_finder.py", validate))
