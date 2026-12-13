#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-risk-manager (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_risk_manager.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto, organizzazione), il registro dei rischi come DICHIARATI dall'utente o LETTI nel testo incollato ed esaminato
(proposta, descrizione dell'azione) con parole e punto: causa, evento, effetto, work package e misure come detti o
scritti; valori di probabilità e impatto SOLO se dichiarati dall'utente (nota che cita le sue parole) o letti nel testo
(i loro numeri compaiono nel testo letto), mai attribuiti dalla skill; documenti, fonti da consultare per categoria,
domande, rinvii e rifiuti, l'esito determinato dalle regole e, in modo euristico, l'assenza di punteggi, livelli o
classi di rischio attribuiti, di rischio inerente o residuo valutato, di prodotti probabilità per impatto, di giudizi
sull'efficacia delle misure e di promesse. NON verifica che il registro comprenda tutti i rischi e NON verifica che i
testi dicano quanto riportato.
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-risk-manager"
FATTI = ("progetto", "organizzazione")
ESSENZIALI = ("progetto", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
DOC_CATEGORIE = {"registro_dei_rischi_interno", "verbale_o_report", "documento_interno", "altro"}
FONTI = {"proposta", "allegati_ga"}
LISTS = ("rischi", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
SCALE_FIELDS = ("probabilita_dichiarata", "impatto_dichiarato")
RISK_KEYS = {"id", "causa", "evento", "effetto", "wp", "misure", "testo_letto", "riferimento_fonte", "fonti_ids",
             "documenti_ids"} | set(SCALE_FIELDS) | vc.META
# Valori di scala: solo come dichiarati o letti, nei due campi esatti qui sotto (esclusi dal controllo sui nomi).
ALLOWED_KEYS = set(SCALE_FIELDS)
EXTRA_KEY_PARTS = ("inerent", "livello", "criticit", "matrice", "priorit", "classe_di_rischio", "esposizione",
                   "efficacia", "valutazione")
# Nessun punteggio, livello o classe attribuiti dalla skill; nessun rischio inerente o residuo valutato; nessun giudizio
# sull'efficacia delle misure.
RISK_SCORE = [
    r"\brischi\w*\s+(?:inerent\w+|residu\w+|lord\w+|nett\w+)\b",
    r"\b(?:livello|indice|punteggio|classe|grado|categoria|soglia)\s+di\s+(?:rischio|criticità|esposizione)\b",
    # «rischi critici» resta ammesso: è il nome della tabella dei rischi letta nella proposta e nella descrizione
    # dell'azione (descrizione neutra di un testo, non un livello attribuito dalla skill).
    r"\brischi\w*\s+(?:alt\w+|bass\w+|medi\w+|elevat\w+|moderat\w+|accettabil\w+|inaccettabil\w+|"
    r"trascurabil\w+|grav\w+|prioritari\w+|rilevant\w+|significativ\w+)\b",
    r"\b(?:probabilità|impatto)\s+(?:è\s+|risulta\s+|sarebbe\s+)?(?:molto\s+)?(?:alt\w+|bass\w+|medi\w+|elevat\w+|"
    r"moderat\w+|trascurabil\w+|grav\w+)\b",
    r"\b(?:prodotto|moltiplicazion\w+)\s+(?:di|tra|fra|della|delle)\s+probabilità\s+e\s+impatto\b|"
    r"\bp\s*[x×*]\s*i\b|\bprobabilità\s*[x×*]\s*impatto\b",
    r"\bmisur\w+\s+(?:di\s+\w+\s+)?(?:è\s+|sono\s+|risulta\s+|risultano\s+|appare\s+|appaiono\s+)?(?:efficac\w+|"
    r"inefficac\w+|credibil\w+|sufficient\w+|insufficient\w+|robust\w+)\b",
    r"\b(?:mitigat[oa]|sotto\s+controllo|neutralizzat[oa]|scongiurat[oa])\b",
]
EXTRA_MERIT = RISK_SCORE + vc.RISK_ESTIMATE + vc.TIME_FORECAST + vc.PROMISE


def lenient(path):
    """Valori dei fatti e valori di scala come dichiarati o letti."""
    return vc.is_value_path(path) or path.endswith(SCALE_FIELDS)


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, lenient=lenient,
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

    # Un rischio dichiarato dall'utente è una voce del registro (la sua dichiarazione è la fonte): DICHIARATO chiude la
    # voce; un rischio citato da un testo non incollato resta aperto finché il testo non è fornito.
    open_items, targets, _ = vc.check_register(
        doc["rischi"], errs, label="rischio", keys=RISK_KEYS, by_id=by_id, docs=docs, required_text=("evento",),
        optional_text=("causa", "effetto", "wp", "misure") + SCALE_FIELDS, as_written=SCALE_FIELDS,
        null_when_unresolved=("causa", "effetto", "wp", "misure") + SCALE_FIELDS, null_when_not_applicable=SCALE_FIELDS, closed=("VERIFICATO", "DICHIARATO", "NON_APPLICABILE"))
    for i, r in enumerate(doc["rischi"], 1):
        if not isinstance(r, dict):
            continue
        lab = f"rischio {i}"
        for f in SCALE_FIELDS:
            if r.get(f) is None:
                continue
            if r.get("examined") is not True:
                note = r.get("note") if isinstance(r.get("note"), str) else ""
                if r.get("status") != "DICHIARATO" or "«" not in note:
                    errs.append(f"{lab}: {f} solo come dichiarato dall'utente (DICHIARATO, con le sue parole citate tra «…» "
                                "nella nota) o letto nel testo incollato: la skill non attribuisce valori di scala")
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("rischi",))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    if vc.examined_categories(by_id) and not doc["rischi"]:
        errs.append("rischi: un testo è incollato ed esaminato: il registro riporta almeno un rischio letto (o dichiara "
                    "NON_APPLICABILE la fonte che non ne contiene)")
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id, registers=("rischi",),
                     open_items=open_items, open_reason="rischi da confermare, non verificabili o in conflitto",
                     ask_text=False, extra_blockers=() if doc["rischi"] else ("nessun rischio dichiarato o letto",))
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_risk_manager.py", validate))
