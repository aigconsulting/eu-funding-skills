#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-similar-projects-finder (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_similar_projects_finder.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto dell'utente, organizzazione), il registro dei progetti già finanziati letti nelle schede delle banche dati
ufficiali (aperte con gli strumenti dell'ambiente o incollate) o dichiarati, con i campi come scritti o detti, il giudizio
di lavoro (vicino, parziale, diverso) solo per i progetti letti e sempre con il motivo, l'ordine per gruppi, documenti,
fonti, domande, rinvii e rifiuti, l'esito determinato dalle regole e, in modo euristico, l'assenza di giudizi di
finanziabilità, graduatorie e medie. NON verifica che il giudizio sia giusto né che le schede dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-similar-projects-finder"
FATTI = ("progetto_utente", "organizzazione")
ESSENZIALI = ("progetto_utente", "organizzazione")
DOC_CATEGORIE = {"documento_interno", "altro"}
FONTI = {"scheda_progetto_finanziato"}
SCHEDE = "scheda_progetto_finanziato"
LISTS = ("progetti", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
READ_KEYS = {"testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
AS_WRITTEN = ("titolo", "identificativo", "programma_o_fondo", "periodo", "importo", "beneficiario", "luogo")
JUDGEMENT = ("vicinanza", "confronto", "spunto")
BANCHE = {"CORDIS", "Kohesio", "OpenCoesione", "KEEP", "altro"}
GIUDIZI = ("vicino", "parziale", "diverso")
PROJ_KEYS = {"id", "banca_dati", "sintesi"} | set(AS_WRITTEN) | set(JUDGEMENT) | READ_KEYS
EXTRA_KEY_PARTS = ("benchmark", "qualita", "successo", "media_", "mediana", "classific", "posizion", "punteggi", "esito")
# The judgement compares with the user's project; it never forecasts funding, ranks quality or averages amounts.
NO_FORECAST = re.compile(
    r"\b(?:sar[àa]|verr[àa]|potr(?:à|a|ebbe))\s+(?:sicuramente\s+)?finanziat\w*|\bfinanziabil\w*|\bprobabilit\w*|"
    r"\bgarantit\w*|\b(?:il|la|i|le)\s+(?:migliore|migliori|peggiore|peggiori)\b|\b(?:più|meno)\s+(?:riuscit|vincent|"
    r"meritevol)\w*|\bmedia\s+(?:dei|delle|degli)\s+(?:contribut|import|finanziament)\w*|\bin\s+media\b", re.I)
EXTRA_MERIT = vc.QUALITY_JUDGEMENT + vc.CAUSAL_CLAIM + vc.PROMISE
CONTENT_PATH_RE = re.compile(r"^/progetti\[\d+\]/(?:" + "|".join(AS_WRITTEN + ("confronto", "spunto")) + r")$")


def lenient(path):
    """Valori dei fatti, campi dei progetti come scritti o detti, motivo e spunto del giudizio."""
    return vc.is_value_path(path) or CONTENT_PATH_RE.match(path) is not None


def check_judgements(progetti, errs):
    ranks = []
    for i, p in enumerate(progetti, 1):
        if not isinstance(p, dict):
            continue
        lab = f"progetto {i}"
        g = p.get("vicinanza")
        if g is None:
            if p.get("confronto") is not None or p.get("spunto") is not None:
                errs.append(f"{lab}: senza giudizio, confronto e spunto sono null")
        else:
            if p.get("examined") is not True:
                errs.append(f"{lab}: si giudica solo un progetto letto nella sua scheda (examined true): un progetto "
                            "dichiarato resta senza giudizio")
            if not isinstance(p.get("confronto"), str) or len(p["confronto"].strip()) < 15:
                errs.append(f"{lab}: la vicinanza porta il confronto (almeno 15 caratteri)")
            if p.get("spunto") is not None and (not isinstance(p["spunto"], str) or not p["spunto"].strip()):
                errs.append(f"{lab}: spunto è null o un testo")
            if g == "diverso" and not (isinstance(p.get("spunto"), str) and p["spunto"].strip()):
                errs.append(f"{lab}: un progetto diverso resta nel registro con lo spunto che offre (aggiornare l'idea o "
                            "un altro progetto)")
        for f in ("confronto", "spunto", "sintesi"):
            v = p.get(f)
            if isinstance(v, str) and NO_FORECAST.search(v):
                errs.append(f"{lab}: {f} non prevede finanziamenti né classifica o media i progetti")
        ranks.append(GIUDIZI.index(g) if g in GIUDIZI else len(GIUDIZI))
    if ranks != sorted(ranks):
        errs.append("progetti: ordine per gruppi (vicino, parziale, diverso, non giudicati), dentro ogni gruppo l'ordine "
                    "di lettura")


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

    groups = {}
    for p in doc["progetti"]:
        if isinstance(p, dict):
            groups[p.get("vicinanza")] = groups.get(p.get("vicinanza"), 0) + 1
    if any(n > 6 for n in groups.values()):
        errs.append("progetti: al massimo 6 per gruppo di vicinanza, perché nessun gruppo resti nascosto")
    open_p, targets, _ = vc.check_register(
        doc["progetti"], errs, label="progetto", keys=PROJ_KEYS, by_id=by_id, docs=docs,
        enums={"banca_dati": BANCHE | {None}, "vicinanza": set(GIUDIZI) | {None}}, required_text=("titolo",),
        optional_text=AS_WRITTEN[1:] + ("sintesi",), as_written=AS_WRITTEN, as_said=AS_WRITTEN,
        null_when_unresolved=AS_WRITTEN[1:])
    for i, p in enumerate(doc["progetti"], 1):
        if not isinstance(p, dict):
            continue
        lab = f"progetto {i}"
        if p.get("examined") is True and p.get("status") != "CONFLITTO_FONTI" and not any(
                by_id.get(x, {}).get("categoria") == SCHEDE and by_id[x].get("examined") is True
                for x in p.get("fonti_ids") or [] if isinstance(x, str)):
            errs.append(f"{lab}: un progetto letto si legge nella sua scheda (fonte scheda_progetto_finanziato esaminata): "
                        "nessun progetto, importo o beneficiario a memoria")
        if p.get("status") == "DICHIARATO" and not vc.QUOTE_RE.search(p.get("note") or ""):
            errs.append(f"{lab}: un progetto dichiarato cita tra «…» le parole dell'utente che lo nominano")
    check_judgements(doc["progetti"], errs)

    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("progetti",))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    extra = [] if doc["progetti"] else ["nessun progetto letto o dichiarato"]
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id, registers=("progetti",),
                     open_items=open_p, open_reason="progetti dichiarati e non letti nella loro scheda, da confermare o in "
                     "conflitto", primary=SCHEDE, extra_blockers=extra)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_similar_projects_finder.py", validate))
