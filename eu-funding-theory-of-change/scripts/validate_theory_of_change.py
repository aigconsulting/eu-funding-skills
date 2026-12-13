#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-theory-of-change (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_theory_of_change.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto, organizzazione), gli anelli della catena (input, attività, output, outcome, impatto) e le assunzioni SOLO come
dichiarati dall'utente o letti in un testo incollato ed esaminato (call o topic, proposta, studi forniti), i collegamenti
fra anelli come dichiarati, letti o proposti dalla skill come caselle PROPOSTA senza meccanismo, la catena intera nella
scheda operativa, numeri solo come scritti o detti, documenti, fonti da consultare per categoria, domande, rinvii e
rifiuti, l'esito determinato dalle regole e, in modo euristico, l'assenza di nessi causali dati per dimostrati, di impatti
promessi, di giudizi di qualità e di promesse. NON verifica che la catena regga né che i testi dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-theory-of-change"
FATTI = ("progetto", "organizzazione")
ESSENZIALI = ("progetto", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
LIVELLI = ("input", "attivita", "output", "outcome", "impatto")  # ordine della catena
CATENA = ("attivita", "output", "outcome", "impatto")  # livelli presenti nella scheda operativa (anche come PROPOSTA)
DOC_CATEGORIE = {"studio_o_evidenza", "documento_interno", "altro"}
FONTI = {"call_o_topic", "proposta"}
LISTS = ("anelli", "collegamenti", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
READ_KEYS = {"testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
ANELLO_CONTENT = ("descrizione", "destinatari")
ANELLO_KEYS = {"id", "livello"} | set(ANELLO_CONTENT) | READ_KEYS
LINK_CONTENT = ("meccanismo",)
LINK_KEYS = {"id", "da", "a", "assunzioni_ids"} | set(LINK_CONTENT) | READ_KEYS
CLOSED = ("VERIFICATO", "DICHIARATO", "NON_APPLICABILE")
EXTRA_KEY_PARTS = ("causalit", "attribuzion", "plausibil", "certezz", "dimostraz", "forza_del", "efficaci")
EXTRA_MERIT = vc.CAUSAL_CLAIM + vc.QUALITY_JUDGEMENT + vc.PROMISE + [
    r"\b(?:impatt\w+|outcome|risultat\w+)\s+(?:\w+\s+)?(?:garantit|assicurat|cert[oi]\b|sicur[oi]\b|inevitabil|scontat)\w*",
    r"\b(?:catena|teoria|logica)\s+(?:del\s+cambiamento\s+|d'intervento\s+)?(?:è\s+|risulta\s+)?(?:plausibil|regge|"
    r"funziona|tiene|solid|coerent|robust)\w*",
]
CONTENT_PATH_RE = re.compile(r"^/(?:anelli\[\d+\]/(?:descrizione|destinatari)|collegamenti\[\d+\]/meccanismo)$")


def lenient(path):
    """Valori dei fatti e contenuti come detti o letti (i numeri li controlla check_as_said/as_written)."""
    return vc.is_value_path(path) or CONTENT_PATH_RE.match(path) is not None


def check_links(doc, anelli, errs):
    rank = {lv: i for i, lv in enumerate(LIVELLI)}
    for i, c in enumerate(doc["collegamenti"], 1):
        if not isinstance(c, dict):
            continue
        lab = f"collegamento {i}"
        ends = []
        for f in ("da", "a"):
            x = c.get(f)
            if x not in anelli:
                errs.append(f"{lab}: {f} '{x}' non è l'id di un anello")
            elif anelli[x].get("livello") == "assunzione":
                errs.append(f"{lab}: {f} '{x}' è un'assunzione: le assunzioni si collegano con assunzioni_ids")
            else:
                ends.append(anelli[x].get("livello"))
        if c.get("da") is not None and c.get("da") == c.get("a"):
            errs.append(f"{lab}: da e a coincidono")
        ids = vc.check_ids(c.get("assunzioni_ids"), anelli, lab, errs, "assunzioni_ids")
        for x in ids:
            if anelli[x].get("livello") != "assunzione":
                errs.append(f"{lab}: assunzioni_ids '{x}' non è un anello di livello assunzione")
        if c.get("status") == "PROPOSTA":
            if ids:
                errs.append(f"{lab}: un collegamento PROPOSTA non porta assunzioni (le dichiara l'utente o si leggono)")
            if len(ends) == 2 and None not in ends and ends[0] in rank and ends[1] in rank and rank[ends[1]] <= rank[ends[0]]:
                errs.append(f"{lab}: la skill propone collegamenti solo in avanti lungo la catena (input, attività, output, "
                            "outcome, impatto)")


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, merit=vc.MERIT_DESIGN, lenient=lenient)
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

    open_a, targets, anelli = vc.check_register(
        doc["anelli"], errs, label="anello", keys=ANELLO_KEYS, by_id=by_id, docs=docs,
        enums={"livello": set(LIVELLI) | {"assunzione"}}, optional_text=("destinatari",), as_written=ANELLO_CONTENT,
        as_said=ANELLO_CONTENT, null_when_unresolved=("descrizione", "destinatari"), null_when_not_applicable=("destinatari",),
        closed=CLOSED, proposta=ANELLO_CONTENT)
    open_c, t_c, links = vc.check_register(
        doc["collegamenti"], errs, label="collegamento", keys=LINK_KEYS, by_id=by_id, docs=docs, required_text=(),
        optional_text=LINK_CONTENT, as_written=LINK_CONTENT, as_said=LINK_CONTENT, null_when_unresolved=LINK_CONTENT,
        closed=CLOSED, proposta=LINK_CONTENT)
    dup = set(anelli) & set(links)
    if dup:
        errs.append("id ripetuti fra anelli e collegamenti: " + ", ".join(sorted(dup)))
    check_links(doc, anelli, errs)
    targets.update(t_c)
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("anelli", "collegamenti"))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    present = {a.get("livello") for a in doc["anelli"] if isinstance(a, dict)}
    missing = [lv for lv in CATENA if lv not in present]
    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    if missing and not (blocked_data or blocked_fonti):
        errs.append("anelli: la scheda operativa presenta la catena intera, almeno un anello per livello (dichiarato, letto, "
                    "casella PROPOSTA o NON_APPLICABILE); mancano: " + ", ".join(missing))
    extra = [] if doc["collegamenti"] else ["nessun collegamento fra anelli"]
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id,
                     registers=("anelli", "collegamenti"), open_items=open_a or open_c,
                     open_reason="caselle PROPOSTA da compilare o confermare, anelli o collegamenti da confermare, non "
                                 "verificabili o in conflitto",
                     ask_text=False, extra_blockers=extra)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_theory_of_change.py", validate))
