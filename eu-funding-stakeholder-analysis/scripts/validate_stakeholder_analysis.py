#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-stakeholder-analysis (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_stakeholder_analysis.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto, organizzazione), il registro dei portatori di interesse SOLO come dichiarati dall'utente o letti in un testo
incollato ed esaminato (call o topic, proposta, verbali di consultazione, lettere di sostegno forniti): organizzazione o
gruppo (mai persone nominate), ruolo, interesse, coinvolgimento previsto e periodo come detti o scritti (numeri nel testo
letto o nella citazione «…» dell'utente), influenza solo se dichiarata dall'utente o scritta nel testo, nessuna casella
PROPOSTA (nessuna categoria obbligatoria), documenti, fonti da consultare per categoria, domande, rinvii e rifiuti, l'esito determinato
dalle regole e, in modo euristico, l'assenza di valutazioni di influenza o potere attribuite dalla skill, di adesioni
date per acquisite, di dati personali e di promesse. NON verifica che il registro comprenda tutti i portatori di
interesse e NON verifica che i testi dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-stakeholder-analysis"
FATTI = ("progetto", "organizzazione")
ESSENZIALI = ("progetto", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
CATEGORIE = {"partner_del_consorzio", "destinatari", "autorita_pubblica", "societa_civile", "imprese",
             "ricerca_e_formazione", "altro"}
DOC_CATEGORIE = {"verbale_di_consultazione", "lettera_di_sostegno", "accordo_o_impegno", "documento_interno", "altro"}
FONTI = {"call_o_topic", "proposta"}
LISTS = ("portatori", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
CONTENT = ("soggetto", "ruolo", "interesse", "coinvolgimento_previsto", "periodo", "influenza_dichiarata")
ITEM_KEYS = {"id", "categoria", "testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | set(CONTENT) | vc.META
ALLOWED_KEYS = {"influenza_dichiarata"}
EXTRA_KEY_PARTS = ("influenz", "potere", "salienz", "matrice", "priorit", "peso", "classe", "rilevanz", "adesione_acquisit")
# Nessuna valutazione di influenza, potere o rilevanza attribuita dalla skill; nessuna adesione data per acquisita.
STAKE_RATING = [
    r"\b(?:influenza|potere|interesse|peso|salienza|rilevanza|legittimità)\s+(?:è\s+|risulta\s+|appare\s+)?(?:molto\s+)?"
    r"(?:alt|bass|medi|elevat|fort|debol|scars|limitat|decisiv|marginal|cruciale)\w*",
    r"\b(?:stakeholder|portator\w+\s+di\s+interess\w+|attor\w+|soggett\w+|partner)\s+(?:chiave|prioritari\w+|strategic\w+|"
    r"marginal\w+|critic\w+|secondari\w+|principal\w+)\b",
    r"\b(?:ha|hanno)\s+(?:già\s+)?(?:aderito|accettato|sottoscritto|confermato\s+(?:la\s+|il\s+)?(?:partecipazione|adesione|"
    r"sostegno|impegno))\b|\badesione\s+(?:acquisit|garantit|cert|sicur|confermat)\w*",
]
EXTRA_MERIT = STAKE_RATING + vc.QUALITY_JUDGEMENT + vc.PROMISE
CONTENT_PATH_RE = re.compile(r"^/portatori\[\d+\]/(?:" + "|".join(CONTENT) + r")$")
# Persone nominate con un titolo («dott. Bianchi», «sig.ra Neri»): i portatori si indicano per organizzazione e ruolo.
PERSON_RE = re.compile(r"(?<![\w.])(?:sig\.(?:ra)?|signor[ae]?|dott\.(?:ssa)?|dottor(?:essa)?|prof\.(?:ssa)?|"
                       r"professor(?:e|essa)?|ing\.|avv\.|arch\.|geom\.|on\.|mr\.?|mrs\.?|ms\.?|dr\.?)\s+[A-Z][a-zà-ù]+")


def person_check(path, s):
    if PERSON_RE.search(s):
        return (f"dato personale: persona nominata in {path} ('{s[:50]}'): i portatori di interesse si indicano per "
                "organizzazione, gruppo e ruolo, mai per nome")
    return None


WORD_RE = re.compile(r"[^\W\d_]{3,}|\d+")


def check_declared_word(it, lab, errs):
    """`influenza_dichiarata`: solo come dichiarato dall'utente (DICHIARATO, con le sue parole citate tra «…» nella nota) o scritto
    nel testo letto: la prima parola del valore compare nella citazione dell'utente o nel testo letto."""
    v = it.get("influenza_dichiarata")
    if v is None:
        return
    if it.get("examined") is True:
        source = it.get("testo_letto") if isinstance(it.get("testo_letto"), str) else ""
    else:
        note = it.get("note") if isinstance(it.get("note"), str) else ""
        source = " ".join(vc.QUOTE_RE.findall(note)) if it.get("status") == "DICHIARATO" else ""
    words = WORD_RE.findall(v) if isinstance(v, str) else []
    if not words or words[0].casefold() not in source.casefold():
        errs.append(f"{lab}: influenza_dichiarata solo come dichiarato dall'utente (DICHIARATO, con le sue parole citate tra «…» "
                    "nella nota) o scritto nel testo incollato: la skill non valuta influenza o potere")


def lenient(path):
    """Valori dei fatti e contenuti delle voci come detti o letti (i numeri li controlla check_as_said/as_written)."""
    return vc.is_value_path(path) or CONTENT_PATH_RE.match(path) is not None


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, merit=vc.MERIT_DESIGN, lenient=lenient,
                              allowed_keys=ALLOWED_KEYS, extra_text_checks=(person_check,))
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
        doc["portatori"], errs, label="portatore", keys=ITEM_KEYS, by_id=by_id, docs=docs, enums={"categoria": CATEGORIE},
        required_text=("soggetto",), optional_text=CONTENT[1:], as_written=CONTENT, as_said=CONTENT,
        null_when_unresolved=CONTENT[1:], closed=("VERIFICATO", "DICHIARATO", "NON_APPLICABILE"), proposta=CONTENT)
    vc.check_proposta_slots(doc["portatori"], errs, label="portatore", field="categoria")  # nessuna categoria obbligatoria
    for i, it in enumerate(doc["portatori"], 1):
        if isinstance(it, dict):
            check_declared_word(it, f"portatore {i}", errs)
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("portatori",))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id, registers=("portatori",),
                     open_items=open_items,
                     open_reason="caselle PROPOSTA da compilare, portatori da confermare, non verificabili o in conflitto",
                     ask_text=False,
                     extra_blockers=() if doc["portatori"] else ("nessun portatore di interesse dichiarato o letto",))
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_stakeholder_analysis.py", validate))
