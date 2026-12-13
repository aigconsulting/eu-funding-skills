#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-needs-assessment (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_needs_assessment.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto, organizzazione), il registro di problemi, cause, effetti e bisogni SOLO come dichiarati dall'utente o letti in
un testo incollato ed esaminato (call o topic, proposta, studio, statistica o indagine forniti, con data): gruppo
interessato, territorio ed evidenza come detti o scritti (in una voce letta i numeri compaiono nel testo letto, in una
voce dichiarata nella citazione «…» dell'utente), priorità solo se dichiarata dall'utente o scritta nel testo, nessuna
casella PROPOSTA (il registro non ha tipi obbligatori), collegamenti fra voci, documenti, fonti da consultare per categoria, domande,
rinvii e rifiuti, l'esito determinato dalle regole e, in modo euristico, l'assenza di dati di contesto a memoria, di
gerarchie di priorità decise dalla skill, di giudizi di qualità e di promesse. NON verifica che il registro comprenda
tutti i bisogni e NON verifica che i testi dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-needs-assessment"
FATTI = ("progetto", "organizzazione")
ESSENZIALI = ("progetto", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
TIPI = {"problema", "causa", "effetto", "bisogno"}
DOC_CATEGORIE = {"studio_o_analisi", "statistica", "consultazione_o_indagine", "documento_interno", "altro"}
FONTI = {"call_o_topic", "proposta"}
LISTS = ("bisogni", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
CONTENT = ("descrizione", "gruppo_interessato", "territorio", "evidenza", "priorita_dichiarata")
ITEM_KEYS = {"id", "tipo", "collegata_a", "testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | set(CONTENT) | vc.META
ALLOWED_KEYS = {"priorita_dichiarata"}
EXTRA_KEY_PARTS = ("priorit", "gravit", "severit", "urgenz", "gap_calcolat", "benchmark", "classifica", "peso")
# Nessuna gerarchia di priorità decisa dalla skill e nessun dato di contesto a memoria.
NEEDS_RANK = [
    r"\b(?:bisogn|problem|caus)\w*\s+(?:più\s+)?(?:prioritari|urgent|grav|critic|principal|primari|centrali|decisiv)\w*",
    r"\bpriorità\s+(?:è\s+)?(?:alt|bass|medi|massim|elevat|assolut|prima|second)\w*|\bprima\s+priorità\b",
    r"\bpiù\s+(?:urgent|grav|prioritari|critic|rilevant|important|sentit)\w*",
    r"\b(?:secondo\s+(?:i\s+dati|le\s+statistiche)\s+(?:disponibili|ufficiali|europee|nazionali)|"
    r"dati\s+(?:eurostat|istat|ocse)\s+(?:indicano|mostrano|dicono))\b",
]
EXTRA_MERIT = NEEDS_RANK + vc.QUALITY_JUDGEMENT + vc.CAUSAL_CLAIM + vc.PROMISE
CONTENT_PATH_RE = re.compile(r"^/bisogni\[\d+\]/(?:" + "|".join(CONTENT) + r")$")


WORD_RE = re.compile(r"[^\W\d_]{3,}|\d+")


def check_declared_word(it, lab, errs):
    """`priorita_dichiarata`: solo come dichiarato dall'utente (DICHIARATO, con le sue parole citate tra «…» nella nota) o scritto
    nel testo letto: la prima parola del valore compare nella citazione dell'utente o nel testo letto."""
    v = it.get("priorita_dichiarata")
    if v is None:
        return
    if it.get("examined") is True:
        source = it.get("testo_letto") if isinstance(it.get("testo_letto"), str) else ""
    else:
        note = it.get("note") if isinstance(it.get("note"), str) else ""
        source = " ".join(vc.QUOTE_RE.findall(note)) if it.get("status") == "DICHIARATO" else ""
    words = WORD_RE.findall(v) if isinstance(v, str) else []
    if not words or words[0].casefold() not in source.casefold():
        errs.append(f"{lab}: priorita_dichiarata solo come dichiarato dall'utente (DICHIARATO, con le sue parole citate tra «…» "
                    "nella nota) o scritto nel testo incollato: la skill non decide le priorità")


def lenient(path):
    """Valori dei fatti e contenuti delle voci come detti o letti (i numeri li controlla check_as_said/as_written)."""
    return vc.is_value_path(path) or CONTENT_PATH_RE.match(path) is not None


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, merit=vc.MERIT_DESIGN, lenient=lenient,
                              allowed_keys=ALLOWED_KEYS)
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

    open_items, targets, index = vc.check_register(
        doc["bisogni"], errs, label="voce", keys=ITEM_KEYS, by_id=by_id, docs=docs, enums={"tipo": TIPI},
        optional_text=CONTENT[1:], as_written=CONTENT, as_said=CONTENT, null_when_unresolved=CONTENT[1:],
        closed=("VERIFICATO", "DICHIARATO", "NON_APPLICABILE"), proposta=CONTENT)
    vc.check_proposta_slots(doc["bisogni"], errs, label="voce", field="tipo")  # nessun tipo obbligatorio: nessuna casella
    vc.check_links(doc["bisogni"], index, "voce", errs)
    for i, it in enumerate(doc["bisogni"], 1):
        if isinstance(it, dict):
            check_declared_word(it, f"voce {i}", errs)
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("bisogni",))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id, registers=("bisogni",),
                     open_items=open_items,
                     open_reason="voci PROPOSTA da compilare, voci da confermare, non verificabili o in conflitto",
                     ask_text=False, extra_blockers=() if doc["bisogni"] else ("nessun problema o bisogno dichiarato o letto",))
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_needs_assessment.py", validate))
