#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-financial-checker (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_financial_checker.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(opportunità, organizzazione) e la forma del sostegno come dichiarati o letti, il registro dei parametri finanziari della
call (tasso di finanziamento, costi indiretti, budget della call o del topic, contributo per progetto, massimale,
prefinanziamento) SOLO come letti nei testi della call incollati o come detti dall'utente (aperti finché non si
leggono), il registro delle voci di budget come dichiarate o lette nel piano dell'utente, l'aritmetica SOLO su valori
dichiarati o letti, ricalcolata e mostrata come tale (formula e operandi, mai come contributo spettante), documenti,
fonti da consultare per categoria, domande, rinvii e rifiuti, l'esito determinato dalle regole e, in modo euristico,
l'assenza di tassi o importi a memoria, di contributi presentati come spettanti e di giudizi di ammissibilità delle
spese. NON valuta il budget e NON verifica che i testi dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-financial-checker"
FATTI = ("opportunita", "organizzazione", "forma_sostegno")
ESSENZIALI = ("opportunita", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
FORME = {"costi_effettivi", "somma_forfettaria", "costi_unitari", "tasso_forfettario", "misto", "altro"}
PARAMETRI = {"tasso_di_finanziamento", "costi_indiretti", "budget_della_call", "budget_del_topic",
             "contributo_per_progetto", "massimale", "prefinanziamento", "altro"}
PARAMETRI_BASE = ("tasso_di_finanziamento",)  # nella scheda operativa, anche come casella PROPOSTA
CATEGORIE = {"personale", "subappalto", "beni_e_servizi", "attrezzature", "viaggi", "sostegno_finanziario_a_terzi",
             "costi_indiretti", "altro"}
UNITA_PARAM = {"percentuale", "euro", "altro"}
UNITA_VOCE = {"euro", "altro"}
DOC_CATEGORIE = {"budget_o_piano_finanziario", "documento_interno", "altro"}
FONTI = {"pagina_del_topic_o_avviso", "call_document_o_work_programme", "regole_finanziarie_del_programma"}
LISTS = ("parametri", "voci", "aritmetica", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered",
         "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
READ_KEYS = {"testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
PARAM_KEYS = {"id", "tipo", "valore", "numero", "unita"} | READ_KEYS
VOCE_CONTENT = ("descrizione", "beneficiario", "importo")
VOCE_KEYS = {"id", "categoria", "numero", "unita"} | set(VOCE_CONTENT) | READ_KEYS
VOCI_CLOSED = ("VERIFICATO", "DICHIARATO", "NON_APPLICABILE")  # il piano di budget è dell'utente
EXTRA_KEY_PARTS = ("contribut", "grant", "sovvenzion", "cofinanz", "fabbisogn", "spettant", "ottenibil", "quota_ue",
                   "quota_propria", "liquidit", "cash", "esito", "ammontare_finanziat")
CONTENT_PATH_RE = re.compile(r"^/(?:parametri\[\d+\]/(?:valore|unita)|voci\[\d+\]/(?:importo|unita|beneficiario))$")
EXTRA_MERIT = vc.GRANT_CLAIM + vc.SPEND_DECIDED + vc.COST_DECIDED + vc.CALL_STATUS_CLAIM + vc.PROMISE
# Tassi «tipici» scritti a memoria («il tasso standard», «di solito il 70%»).
RATE_MEMORY = [
    r"\btass\w+\s+(?:di\s+finanziamento\s+|di\s+rimborso\s+|forfettari\w+\s+)?(?:standard|usual\w*|tipic\w*|abitual\w*|"
    r"consuet\w*|normal\w*|di\s+solito|generalmente|in\s+genere)\b",
]


def lenient(path):
    """Valori dei fatti; valore e unità dei parametri; importo, unità e beneficiario delle voci, come detti o letti."""
    return vc.is_value_path(path) or CONTENT_PATH_RE.match(path) is not None


def budget_memory(path, s):
    """Importi in milioni o miliardi e tassi «tipici» fuori dai campi come scritti, dai campi di fonte e dalle citazioni."""
    if lenient(path):
        return None
    t = vc.strip_user_quotes(s)
    if any(re.search(rx, t, re.I) for rx in vc.BUDGET_MEMORY + RATE_MEMORY):
        return f"importo o tasso fuori dai campi come scritti o detti (a memoria?) in {path}: '{s[:60]}'"
    return None


def check_values(items, units, label, text_field, errs):
    for i, v in enumerate(items, 1):
        if not isinstance(v, dict):
            continue
        lab = f"{label} {i}"
        if v.get(text_field) is None and (v.get("numero") is not None or v.get("unita") is not None):
            errs.append(f"{lab}: {text_field} null: numero e unita null")
        if v.get(text_field) is not None and v.get("unita") not in units:
            errs.append(f"{lab}: unita '{v.get('unita')}' non ammessa (ammesse: {', '.join(sorted(units))})")
        vc.check_number_as_written(v, lab, errs, text_field=text_field)


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, lenient=lenient,
                              extra_text_checks=[budget_memory])
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.EU_SKILLS if skills is None else set(skills)) - {SELF}
    for k in FATTI:
        if not vc.check_fact(doc[k], k, errs, enum=FORME if k == "forma_sostegno" else None,
                             identity=(k == "opportunita")):
            return errs
    st = {k: doc[k].get("status") for k in FATTI}
    by_id = vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)
    docs = vc.doc_index(doc["documenti"])

    # Parametri della call: letti nei testi della call (chiusi) o detti dall'utente (aperti); mai a memoria.
    open_p, targets, parametri = vc.check_register(
        doc["parametri"], errs, label="parametro", keys=PARAM_KEYS, by_id=by_id, docs=docs, enums={"tipo": PARAMETRI},
        required_text=("valore",), as_written=("valore",), as_said=("valore",),
        null_when_unresolved=("valore", "numero", "unita"), proposta=("valore", "numero", "unita"), conflict_form=True)
    check_values(doc["parametri"], UNITA_PARAM, "parametro", "valore", errs)
    seen = {}
    for i, p in enumerate(doc["parametri"], 1):
        if not isinstance(p, dict):
            continue
        if p.get("examined") is True and p.get("status") != "CONFLITTO_FONTI" and not any(
                by_id.get(x, {}).get("examined") is True for x in p.get("fonti_ids") or [] if isinstance(x, str)):
            errs.append(f"parametro {i}: un parametro della call si legge nei testi della call incollati (fonti_ids con "
                        "una fonte esaminata), non in un documento dell'utente")
        if p.get("status") == "PROPOSTA" and p.get("tipo") not in PARAMETRI_BASE:
            errs.append(f"parametro {i}: casella PROPOSTA solo per {', '.join(PARAMETRI_BASE)}")
        if p.get("tipo") != "altro" and p.get("status") not in ("CONFLITTO_FONTI", None):
            if p.get("tipo") in seen:
                errs.append(f"parametro {i}: '{p['tipo']}' è già registrato: due valori per lo stesso parametro sono "
                            "CONFLITTO_FONTI su una voce (la skill non sceglie)")
            seen.setdefault(p.get("tipo"), i)

    # Voci di budget: dichiarate dall'utente o lette nel suo piano di budget fornito.
    open_v, t_v, voci = vc.check_register(
        doc["voci"], errs, label="voce", keys=VOCE_KEYS, by_id=by_id, docs=docs, enums={"categoria": CATEGORIE},
        optional_text=VOCE_CONTENT[1:], as_written=VOCE_CONTENT, as_said=VOCE_CONTENT,
        null_when_unresolved=("importo", "numero", "unita"), closed=VOCI_CLOSED, conflict_form=True)
    check_values(doc["voci"], UNITA_VOCE, "voce", "importo", errs)
    for i, v in enumerate(doc["voci"], 1):
        if isinstance(v, dict) and v.get("examined") is True and v.get("status") != "CONFLITTO_FONTI" and not any(
                docs.get(x, {}).get("examined") is True for x in v.get("documenti_ids") or [] if isinstance(x, str)):
            errs.append(f"voce {i}: una voce di budget letta si legge nel piano di budget fornito dall'utente "
                        "(documenti_ids con un documento esaminato), non nei testi della call")
    dup = set(parametri) & set(voci)
    if dup:
        errs.append("id ripetuti fra parametri e voci: " + ", ".join(sorted(dup)))

    # Aritmetica: operandi fra parametri e voci DICHIARATO o VERIFICATO; somme e differenze solo fra voci; mostrata come
    # aritmetica sui valori indicati (formula e operandi), mai come contributo.
    valori = {k: dict(v, gruppo="voce") for k, v in voci.items()}
    valori.update({k: dict(p, gruppo="parametro") for k, p in parametri.items()})
    # Il risultato di un'operazione precedente può entrare in una successiva (formula a passi, ciascuno ricalcolato).
    for i, a in enumerate(doc["aritmetica"], 1):
        if not isinstance(a, dict):
            continue
        ops = [x for x in a.get("operandi") or [] if isinstance(x, str)]
        later = [x for x in ops if x not in valori and any(isinstance(b, dict) and b.get("id") == x
                                                           for b in doc["aritmetica"][i - 1:])]
        if later:
            errs.append(f"aritmetica {i}: un operando che è un'operazione deve precederla: {', '.join(later)}")
        if a.get("operazione") in ("somma", "differenza") and any(valori.get(x, {}).get("gruppo") != "voce" for x in ops
                                                                   if x in valori):
            errs.append(f"aritmetica {i}: somme e differenze solo fra voci di budget (o somme di voci); un parametro della "
                        "call entra solo in un prodotto o in un rapporto mostrati come tali")
        if isinstance(a.get("id"), str) and vc.is_number(a.get("risultato")) and a["id"] not in valori:
            vs = [valori.get(x) for x in ops]
            if vs and all(isinstance(v, dict) for v in vs):
                units = [v.get("unita") for v in vs]
                unit = (units[0] if a.get("operazione") in ("somma", "differenza") else
                        next((u for u in units if u != "percentuale"), "percentuale") if a.get("operazione") == "prodotto"
                        else "altro")
                grp = "voce" if a.get("operazione") in ("somma", "differenza") and all(
                    v.get("gruppo") == "voce" for v in vs) else "risultato"
                valori[a["id"]] = {"status": "DICHIARATO", "numero": a["risultato"], "unita": unit, "gruppo": grp}
    vc.check_aritmetica_dichiarata(doc["aritmetica"], valori, errs, homogeneous="gruppo")

    targets.update(t_v)
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("parametri", "voci"),
                       slots=True)
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    present = {p.get("tipo") for p in doc["parametri"] if isinstance(p, dict)}
    missing = [p for p in PARAMETRI_BASE if p not in present]
    if missing and not (blocked_data or blocked_fonti):
        errs.append("parametri: la scheda operativa presenta il tasso di finanziamento (letto, detto dall'utente, casella "
                    "PROPOSTA da leggere o NON_APPLICABILE); mancano: " + ", ".join(missing))
    extra = [] if doc["voci"] else ["nessuna voce di budget dichiarata o letta"]
    blocked = vc.outcome_rules(doc, errs, subject_scope=True,
                               facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id,
                               registers=("parametri", "voci"), open_items=open_p or open_v,
                               open_reason="parametri detti e non letti, caselle PROPOSTA da leggere, voci o parametri da "
                                           "confermare o in conflitto", extra_blockers=extra)
    if blocked and doc["aritmetica"]:
        errs.append("aritmetica: nessuna operazione in una scheda bloccata")
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_financial_checker.py", validate))
