#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-cost-benefit-analysis (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_cost_benefit_analysis.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto, organizzazione), i parametri dell'analisi (orizzonte, tasso di sconto, metodo, prospettiva, prezzi ombra o
fattori di conversione, valore residuo) SOLO come dichiarati dall'utente o letti nelle linee guida o nella call incollate,
con i numeri come detti o scritti, il registro delle voci di costo e di beneficio con periodo e importo come dichiarati o
letti, le caselle PROPOSTA senza contenuto, le operazioni aritmetiche SOLO su voci dichiarate o lette, ricalcolate e
mostrate come tali (formula e operandi, mai come esito della valutazione: nessun VAN, TIR o rapporto benefici/costi
presentato come risultato, nessuna attualizzazione), documenti, fonti da consultare per categoria, domande, rinvii e
rifiuti, l'esito determinato dalle regole e, in modo euristico, l'assenza di tassi o prezzi ombra a memoria, di
conclusioni sulla desiderabilità del progetto e di sensitività inventate. NON valuta il progetto e NON verifica che i
testi dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-cost-benefit-analysis"
FATTI = ("progetto", "organizzazione")
ESSENZIALI = ("progetto", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
PARAMETRI = {"orizzonte_temporale", "tasso_di_sconto", "metodo", "prospettiva", "prezzi_ombra_o_fattori_di_conversione",
             "valore_residuo", "altro"}
PARAMETRI_BASE = ("orizzonte_temporale", "tasso_di_sconto", "metodo")  # nella scheda operativa, anche come PROPOSTA
TIPI = {"costo", "beneficio"}
CATEGORIE = {"investimento", "esercizio_e_manutenzione", "beneficio_monetizzato", "beneficio_non_monetizzato",
             "esternalita", "altro"}
UNITA = {"euro", "altro"}
DOC_CATEGORIE = {"studio_di_fattibilita", "budget_o_piano_finanziario", "dati_di_domanda", "documento_interno", "altro"}
FONTI = {"call_o_avviso", "linee_guida_acb"}
LISTS = ("parametri", "voci", "aritmetica", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered",
         "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
READ_KEYS = {"testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
PARAM_KEYS = {"id", "parametro", "valore"} | READ_KEYS
VOCE_CONTENT = ("descrizione", "periodo", "importo")
VOCE_KEYS = {"id", "tipo", "categoria", "numero", "unita"} | set(VOCE_CONTENT) | READ_KEYS
CLOSED = ("VERIFICATO", "DICHIARATO", "NON_APPLICABILE")
EXTRA_KEY_PARTS = ("valore_attuale", "enpv", "fnpv", "_tir", "rapporto_bc", "benefici_costi", "sensitivit", "switching",
                   "scenari", "desiderabil", "redditivit", "attualizzat", "esito")
# Indicatori presentati come esito della valutazione, desiderabilità del progetto, sensitività e tassi a memoria (il nome
# di un indicatore letto nella guida, in `testo_letto`, non è un esito; neppure «metodo: analisi economica come scritta»).
CBA = [
    r"\b(?:van|vane|enpv|fnpv|tir|err|firr|eirr|b/c|valore\s+attuale\s+netto|rapporto\s+(?:benefici\s*[/-]\s*costi|b\s*/\s*c))"
    r"\b\s*(?:\w+\s+){0,2}?(?:è|=|pari|risulta|positiv|negativ|maggior|superior|inferior|sopra|sotto|\d)",
    r"\b(?:progetto|investimento|intervento|opera)\s+(?:\w+\s+)?(?:è\s+|risulta\s+|sarebbe\s+|appare\s+)?(?:economicamente\s+|"
    r"socialmente\s+|finanziariamente\s+)?(?:desiderabil|giustificat|redditizi|vantaggios|efficient|convenient|"
    r"sostenibil)\w*",
    r"\b(?:economicamente|socialmente)\s+(?:desiderabil|giustificat|convenient|vantaggios)\w*",
    r"\bbenefici\s+(?:\w+\s+)?(?:superano|eccedono|compensano|giustificano|prevalgono)\b|\bcosti\s+(?:\w+\s+)?"
    r"(?:superano|eccedono|prevalgono)\b",
    r"\bsensitivit\w+\s+(?:\w+\s+)?(?:mostra|indica|conferma|dimostra|evidenzia)|\bvalor\w+\s+(?:di\s+)?(?:switching|"
    r"soglia|pareggio)\b|\bscenari\w*\s+(?:pessimistic|ottimistic|prudenzial|base|alternativ)\w*",
    r"\btass\w+\s+di\s+sconto\s+(?:\w+\s+)?(?:standard|usual\w*|tipic\w*|raccomandat\w*|comunitari\w*|europe\w*|ue|"
    r"di\s+riferimento|abituale|consueto|corrent\w*)\b",
    r"\b(?:valor\w+|fluss\w+|benefici|costi|import\w+)\s+(?:\w+\s+)?(?:attualizzat|scontat)\w*|\bscontat\w+\s+al\s+\d",
]
EXTRA_MERIT = CBA + vc.QUALITY_JUDGEMENT + vc.PROMISE
INDICATOR_RE = re.compile(r"\b(?:van|vane|enpv|fnpv|tir|err|firr|eirr|b/c|valore\s+attuale|tasso\s+interno|"
                          r"rapporto\s+(?:benefici|b\s*/\s*c)|indicator\w+)\b", re.I)
CONTENT_PATH_RE = re.compile(r"^/(?:parametri\[\d+\]/valore|voci\[\d+\]/(?:descrizione|periodo|importo|unita))$")


def lenient(path):
    """Valori dei fatti; valori dei parametri e periodo, importo e descrizione delle voci come detti o letti."""
    return vc.is_value_path(path) or CONTENT_PATH_RE.match(path) is not None


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, merit=vc.MERIT_DESIGN,
                              lenient=lenient)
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

    # Parametri: dichiarati dall'utente o letti nelle linee guida o nella call incollate; mai a memoria.
    open_p, targets, parametri = vc.check_register(
        doc["parametri"], errs, label="parametro", keys=PARAM_KEYS, by_id=by_id, docs=docs,
        enums={"parametro": PARAMETRI}, required_text=("valore",), as_written=("valore",), as_said=("valore",),
        null_when_unresolved=("valore",), closed=CLOSED, proposta=("valore",))
    seen = {}
    for i, p in enumerate(doc["parametri"], 1):
        if isinstance(p, dict) and p.get("parametro") != "altro" and p.get("status") != "CONFLITTO_FONTI":
            if p.get("parametro") in seen and p.get("status") in CLOSED and seen[p["parametro"]] in CLOSED:
                errs.append(f"parametro {i}: '{p['parametro']}' è già registrato: due valori diversi per lo stesso parametro "
                            "sono CONFLITTO_FONTI (la skill non sceglie)")
            seen.setdefault(p.get("parametro"), p.get("status"))
    open_v, t_v, voci = vc.check_register(
        doc["voci"], errs, label="voce", keys=VOCE_KEYS, by_id=by_id, docs=docs,
        enums={"tipo": TIPI, "categoria": CATEGORIE}, optional_text=VOCE_CONTENT[1:], as_written=VOCE_CONTENT,
        as_said=VOCE_CONTENT, null_when_unresolved=VOCE_CONTENT[1:] + ("numero", "unita"), closed=CLOSED,
        proposta=VOCE_CONTENT)
    for i, v in enumerate(doc["voci"], 1):
        if not isinstance(v, dict):
            continue
        lab = f"voce {i}"
        if v.get("importo") is None and (v.get("numero") is not None or v.get("unita") is not None):
            errs.append(f"{lab}: importo null: numero e unita null")
        if v.get("importo") is not None and v.get("unita") not in UNITA:
            errs.append(f"{lab}: unita '{v.get('unita')}' non ammessa (ammesse: {', '.join(sorted(UNITA))})")
        vc.check_number_as_written(v, lab, errs, text_field="importo")
    dup = set(parametri) & set(voci)
    if dup:
        errs.append("id ripetuti fra parametri e voci: " + ", ".join(sorted(dup)))
    # Aritmetica: solo fra voci (mai con il tasso di sconto o un parametro: nessuna attualizzazione), somme fra voci dello
    # stesso tipo, mostrata come tale e mai come indicatore della valutazione.
    for i, a in enumerate(doc["aritmetica"], 1):
        if isinstance(a, dict) and isinstance(a.get("descrizione"), str) and INDICATOR_RE.search(a["descrizione"]):
            errs.append(f"aritmetica {i}: la descrizione mostra l'operazione sui valori indicati e non la presenta come "
                        "indicatore della valutazione (VAN, TIR, rapporto benefici/costi)")
        if isinstance(a, dict) and any(x in parametri for x in a.get("operandi") or [] if isinstance(x, str)):
            errs.append(f"aritmetica {i}: i parametri (tasso di sconto, orizzonte, prezzi ombra) non entrano nell'aritmetica: "
                        "nessuna attualizzazione né conversione calcolata dalla skill")
    vc.check_aritmetica_dichiarata(doc["aritmetica"], voci, errs, homogeneous="tipo")

    targets.update(t_v)
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("parametri", "voci"))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    present = {p.get("parametro") for p in doc["parametri"] if isinstance(p, dict)}
    missing = [p for p in PARAMETRI_BASE if p not in present]
    if missing and not (blocked_data or blocked_fonti):
        errs.append("parametri: la scheda operativa presenta orizzonte, tasso di sconto e metodo (dichiarati, letti, caselle "
                    "PROPOSTA da compilare o NON_APPLICABILE); mancano: " + ", ".join(missing))
    tipi = {v.get("tipo") for v in doc["voci"] if isinstance(v, dict)}
    extra = [f"nessuna voce di {t}" for t in ("costo", "beneficio") if t not in tipi]
    blocked = vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id,
                               registers=("parametri", "voci"), open_items=open_p or open_v,
                               open_reason="caselle PROPOSTA da compilare, parametri o voci da confermare, non verificabili "
                                           "o in conflitto", ask_text=False, extra_blockers=extra)
    if blocked and doc["aritmetica"]:
        errs.append("aritmetica: nessuna operazione in una scheda bloccata")
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_cost_benefit_analysis.py", validate))
