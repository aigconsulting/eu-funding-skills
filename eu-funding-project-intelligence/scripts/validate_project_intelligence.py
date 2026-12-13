#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-project-intelligence (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_project_intelligence.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(perimetro della ricerca, organizzazione), il registro dei progetti finanziati SOLO come incollati dall'utente (schede
CORDIS, KEEP o del Funding & Tenders Portal, elenchi esportati) o dichiarati, con titolo, identificativo, programma,
periodo, contributo UE, costo totale e partecipanti come scritti o detti, fonte e data; documenti, fonti da consultare per
categoria, domande, rinvii e rifiuti, l'esito determinato dalle regole e, in modo euristico, l'assenza di progetti,
importi o partner a memoria, di benchmark, medie e confronti di qualità. NON valuta i progetti e NON verifica che le
schede dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-project-intelligence"
FATTI = ("perimetro", "organizzazione")
ESSENZIALI = ("perimetro", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
DOC_CATEGORIE = {"elenco_esportato", "documento_interno", "altro"}
FONTI = {"scheda_progetto_finanziato", "call_o_topic"}
SCHEDE = "scheda_progetto_finanziato"
LISTS = ("progetti", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
READ_KEYS = {"testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
AS_WRITTEN = ("titolo_o_acronimo", "identificativo", "programma", "periodo", "contributo_ue", "costo_totale",
              "partecipanti", "sintesi")
PROJ_KEYS = {"id"} | set(AS_WRITTEN) | READ_KEYS
EXTRA_KEY_PARTS = ("benchmark", "confronto", "qualita", "successo", "similarit", "pertinenz", "rilevanz", "media_",
                   "mediana", "classific", "posizion", "lezion", "esito")
INTELLIGENCE = [
    r"\bbenchmark\w*\s+(?:dei|del|delle|degli|sui|sul|sulle|sugli|per)\b|\b(?:come|quale|è\s+una?|sono)\s+(?:\w+\s+)?"
    r"(?:benchmark|best\s+practice|buon\w+\s+pratic\w+)|\b(?:best\s+practice|buon\w+\s+pratic\w+|modell\w+)\s+da\s+"
    r"(?:imitare|seguire|copiare|replicare)\b",
    r"\bfattor\w+\s+(?:\w+\s+)?(?:di|del)\s+successo\s*(?:sono|è|risultano|includono|comprendono|del|della|dei|delle|:)|"
    r"\bsuccesso\s+(?:\w+\s+){0,3}?(?:dipende|dipeso|è\s+dovuto|deriva|derivato)\b|\bprogett\w+\s+(?:di\s+successo|vincent\w+|esemplar\w+|modello\b|"
    r"faro\b|riuscit\w+)",
    r"\b(?:più|meno)\s+(?:innovativ|ambizios|riuscit|efficac|rilevant|simil|pertinent|competitiv|fort|solid|grand|ricc)\w*",
    r"\b(?:migliore|migliori|peggiore|peggiori|top|principal[ei])\s+(?:\w+\s+)?(?:progett|risultat|partenariat|consorzi|"
    r"partner|coordinator)\w*",
    r"\bposizionament\w*\b|\b(?:media|mediana)\s+(?:\w+\s+)?(?:dei|del|delle|degli)\s+(?:contribut|import|budget|cost|"
    r"finanziament|partner|progett)\w*|\b(?:in\s+media|mediamente)\b",
    r"\b(?:simil\w+|analog\w+|vicin\w+|paragonabil\w+)\s+(?:al|alla|ai|alle)\s+(?:vostr|nostr|tu)\w*\s+(?:progett|propost|idea)\w*",
    r"\b(?:vi\s+)?(?:conviene|converrebbe)\s+(?:imitar|copiar|seguir|ispirar)\w*|\b(?:imparare|lezion\w+)\s+(?:da|dal|dai)\s+"
    r"(?:progett|vincitor)\w*",
]
EXTRA_MERIT = INTELLIGENCE + vc.QUALITY_JUDGEMENT + vc.CAUSAL_CLAIM + vc.PROMISE
CONTENT_PATH_RE = re.compile(r"^/progetti\[\d+\]/(?:" + "|".join(AS_WRITTEN) + r")$")


def lenient(path):
    """Valori dei fatti e campi dei progetti come scritti nella scheda incollata o detti dall'utente."""
    return vc.is_value_path(path) or CONTENT_PATH_RE.match(path) is not None


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, merit=vc.MERIT_DESIGN,
                              lenient=lenient)
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.EU_SKILLS if skills is None else set(skills)) - {SELF}
    for k in FATTI:
        if not vc.check_fact(doc[k], k, errs, identity=False):
            return errs
    st = {k: doc[k].get("status") for k in FATTI}
    by_id = vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)
    docs = vc.doc_index(doc["documenti"])
    exports = {k for k, d in docs.items() if d.get("categoria") == "elenco_esportato" and d.get("fornito") is True}

    # Progetti: incollati (scheda o elenco esportato) o dichiarati con le parole dell'utente; mai a memoria.
    open_p, targets, progetti = vc.check_register(
        doc["progetti"], errs, label="progetto", keys=PROJ_KEYS, by_id=by_id, docs=docs, required_text=("titolo_o_acronimo",),
        optional_text=AS_WRITTEN[1:], as_written=AS_WRITTEN, as_said=AS_WRITTEN, null_when_unresolved=AS_WRITTEN[1:])
    for i, p in enumerate(doc["progetti"], 1):
        if not isinstance(p, dict):
            continue
        lab = f"progetto {i}"
        if p.get("examined") is True and p.get("status") != "CONFLITTO_FONTI" and not (
                any(by_id.get(x, {}).get("categoria") == SCHEDE and by_id[x].get("examined") is True
                    for x in p.get("fonti_ids") or [] if isinstance(x, str))
                or any(x in exports for x in p.get("documenti_ids") or [] if isinstance(x, str))):
            errs.append(f"{lab}: un progetto letto si legge nella scheda del progetto incollata (fonte scheda_progetto_finanziato "
                        "esaminata) o nell'elenco esportato fornito: nessun progetto, importo o partner a memoria")
        if p.get("status") == "DICHIARATO" and not vc.QUOTE_RE.search(p.get("note") or ""):
            errs.append(f"{lab}: un progetto dichiarato cita tra «…» le parole dell'utente che lo nominano (fonte: il messaggio "
                        "e la sua data)")

    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("progetti",))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    extra = [] if doc["progetti"] else ["nessun progetto incollato o dichiarato"]
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id, registers=("progetti",),
                     open_items=open_p,
                     open_reason="progetti dichiarati e non letti in una scheda incollata, da confermare o in conflitto",
                     primary=SCHEDE, extra_blockers=extra)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_project_intelligence.py", validate))
