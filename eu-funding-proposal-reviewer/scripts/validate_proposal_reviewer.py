#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-proposal-reviewer (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_proposal_reviewer.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(opportunità, proposta), i riscontri sezione per sezione: ogni criterio o requisito SOLO come letto nei testi incollati
della call o dei criteri (con parole e punto) e, sulla proposta incollata ed esaminata, il riscontro presente, assente o
da confermare con il punto della proposta e la citazione, documenti, fonti da consultare per categoria, domande, rinvii e
rifiuti, l'esito determinato dalle regole e, in modo euristico, l'assenza di punteggi, giudizi di qualità («debole»,
«eccellente»), previsioni di esito e valutazioni simulate. NON valuta la proposta e NON verifica che i testi dicano
quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-proposal-reviewer"
FATTI = ("opportunita", "proposta")
ESSENZIALI = ("opportunita", "proposta")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
TIPI = {"criterio_di_valutazione", "sottocriterio", "requisito_di_contenuto", "requisito_formale", "altro"}
RISCONTRI = {"presente", "assente", "da_confermare", None}
DOC_CATEGORIE = {"proposta", "allegato_della_proposta", "documento_interno", "altro"}
PROPOSTA_DOCS = {"proposta", "allegato_della_proposta"}
FONTI = {"call_o_criteri", "modello_della_proposta"}
PRIMARY = "call_o_criteri"
LISTS = ("riscontri", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
READ_KEYS = {"testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
RIS_KEYS = {"id", "tipo_elemento", "descrizione", "riscontro", "punto_proposta", "citazione_proposta"} | READ_KEYS
VALUE_FIELDS = ("riscontro", "punto_proposta", "citazione_proposta")
EXTRA_KEY_PARTS = ("punteggi", "voto", "gravita", "priorita", "debolezz", "forza", "suggeriment", "raccomandaz",
                   "miglioram", "qualita", "soglia", "probabil", "simulat")
REVIEW = [
    r"\b(?:sezione|testo|proposta|risposta|argomentazione|parte|bozza|criterio)\s+(?:è\s+|risulta\s+|appare\s+|sembra\s+)?"
    r"(?:molto\s+|troppo\s+|poco\s+|abbastanza\s+)?(?:debol|fort|scarn|generic|vag|superficial|eccellent|ottim|"
    r"convincent|insufficient|adeguat|soddisfacent|carent|robust|solid)\w*",
    r"\b(?:un|il)\s+valutatore\s+(?:darebbe|assegnerebbe|giudicherebbe|penalizzerebbe|premierebbe|apprezzerebbe)\b",
    r"\bvalutazione\s+simulata\b",
    r"\b(?:merita|meriterebbe|otterrebbe|prenderebbe|prenderà|otterrà)\s+(?:un\s+)?(?:punteggio|voto|\d)",
    r"\b(?:da\s+migliorare|andrebbe\s+(?:rafforzat|miglior|riscritt|ampliat)\w*|si\s+consiglia\s+di)\b",
]
EXTRA_MERIT = REVIEW + vc.QUALITY_JUDGEMENT + vc.OUTCOME_FORECAST + vc.PROMISE + vc.READINESS_CLAIM
LENIENT_RE = re.compile(r"^/riscontri\[\d+\]/(?:descrizione|punto_proposta)$")


def lenient(path):
    """Valori dei fatti; nome del criterio come scritto e punto della proposta."""
    return vc.is_value_path(path) or LENIENT_RE.match(path) is not None


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, lenient=lenient,
                              extra_text_checks=[vc.check_person_titles])
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.EU_SKILLS if skills is None else set(skills)) - {SELF}
    for k in FATTI:
        if not vc.check_fact(doc[k], k, errs, identity=True):
            return errs
    st = {k: doc[k].get("status") for k in FATTI}
    by_id = vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)
    docs = vc.doc_index(doc["documenti"])
    prop_docs = {k: d for k, d in docs.items() if isinstance(d, dict) and d.get("categoria") in PROPOSTA_DOCS}

    # Riscontri: il criterio si legge nei testi della call o dei criteri; il riscontro si legge nella proposta incollata.
    open_r, targets, _ = vc.check_register(
        doc["riscontri"], errs, label="riscontro", keys=RIS_KEYS, by_id=by_id, docs=docs,
        enums={"tipo_elemento": TIPI, "riscontro": RISCONTRI}, required_text=("descrizione",),
        optional_text=("punto_proposta", "citazione_proposta"), as_written=("descrizione",),
        null_when_unresolved=VALUE_FIELDS, read_only=True, closed=("VERIFICATO", "NON_APPLICABILE"), conflict_form=True)
    da_chiedere = []
    for i, r in enumerate(doc["riscontri"], 1):
        if not isinstance(r, dict):
            continue
        lab = f"riscontro {i}"
        if r.get("examined") is True and r.get("status") != "CONFLITTO_FONTI" and not any(
                by_id.get(x, {}).get("examined") is True for x in r.get("fonti_ids") or [] if isinstance(x, str)):
            errs.append(f"{lab}: un criterio o requisito si legge nei testi della call, dei criteri o del modello incollati "
                        "(fonti_ids con una fonte esaminata), non nella proposta")
        ris, pdocs = r.get("riscontro"), [x for x in r.get("documenti_ids") or [] if x in prop_docs]
        letta = [x for x in pdocs if prop_docs[x].get("examined") is True]
        if ris in ("presente", "assente", "da_confermare") and not letta:
            errs.append(f"{lab}: riscontro '{ris}' solo sulla proposta incollata ed esaminata (documenti_ids con un documento "
                        "'proposta' o 'allegato_della_proposta' esaminato); senza il testo il riscontro è null")
        if ris == "presente" and (vc.is_placeholder(r.get("punto_proposta")) or vc.is_placeholder(r.get("citazione_proposta"))):
            errs.append(f"{lab}: riscontro 'presente' richiede punto_proposta e citazione_proposta (le parole della proposta "
                        "che rispondono all'elemento)")
        if ris == "assente" and (r.get("punto_proposta") is not None or r.get("citazione_proposta") is not None):
            errs.append(f"{lab}: riscontro 'assente': punto_proposta e citazione_proposta null (l'elemento non si trova nelle "
                        "parti esaminate)")
        if ris is None and (r.get("punto_proposta") is not None or r.get("citazione_proposta") is not None):
            errs.append(f"{lab}: punto_proposta e citazione_proposta solo con un riscontro")
        if ris == "da_confermare" and (r.get("status") != "VERIFICATO" or not isinstance(r.get("note"), str)):
            errs.append(f"{lab}: riscontro 'da_confermare' con una nota che dice che cosa manca per concludere")
        if r.get("status") == "VERIFICATO":
            chiuso = ris in ("presente", "assente") and all(prop_docs[x].get("status") == "VERIFICATO" for x in letta)
            if not chiuso:
                open_r = True
                if isinstance(r.get("id"), str):
                    da_chiedere.append(r["id"])
    targets.update({x: "DA_CONFERMARE" for x in da_chiedere})
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("riscontri",))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    read = vc.examined_categories(by_id)
    if PRIMARY in read and not doc["riscontri"] and not (blocked_data or blocked_fonti):
        errs.append("riscontri: il testo della call o dei criteri è incollato ed esaminato: la scheda riporta almeno un "
                    "criterio o requisito letto")
    extra = []
    if not any(isinstance(d, dict) and d.get("examined") is True for d in prop_docs.values()):
        extra.append("testo della proposta non incollato né esaminato")
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id, registers=("riscontri",),
                     open_items=open_r, open_reason="riscontri da confermare, senza testo della proposta o in conflitto",
                     primary=PRIMARY, require_primary_read=True, extra_blockers=extra)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_proposal_reviewer.py", validate))
