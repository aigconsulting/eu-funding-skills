#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-evaluator-simulator (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_evaluator_simulator.py scheda.json

La skill è una GRIGLIA DEI CRITERI (decisione del 2026-12-13): legge criteri, sottocriteri, pesi, soglie e scala nella
call, nel work programme o nel modello di valutazione incollati e collega a ciascun criterio i passaggi della proposta
(sezione e citazione breve). Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed
evidenza, i dati essenziali (proposta, call), i criteri SOLO letti nei testi incollati ed esaminati, con nome, peso,
soglia e scala come scritti, i collegamenti fra criteri e passaggi della proposta come dichiarati, letti o proposti come
caselle PROPOSTA vuote, i punteggi registrati SOLO se dati dall'utente come propria autovalutazione (DICHIARATO, con la
citazione «…» e la provenienza «autovalutazione dell'utente») o letti in un Evaluation Summary Report incollato
(VERIFICATO, con punto e data), le somme di punteggi solo come aritmetica sui valori dichiarati o letti della stessa
provenienza, documenti, fonti da consultare, domande, rinvii e rifiuti, l'esito determinato dalle regole e, in modo
euristico, l'assenza di punteggi attribuiti dalla skill, di punti forti o deboli giudicati dalla skill, di previsioni di
soglia superata o di graduatoria. NON valuta la proposta e NON verifica che i testi dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-evaluator-simulator"
FATTI = ("proposta", "call")
ESSENZIALI = ("proposta", "call")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
LIVELLI = {"criterio", "sottocriterio"}
PROVENIENZE = {"autovalutazione_utente", "esr"}
DOC_CATEGORIE = {"evaluation_summary_report", "autovalutazione_interna", "documento_interno", "altro"}
FONTI = {"call_o_work_programme", "modello_di_valutazione", "proposta"}
CRIT_FONTI = {"call_o_work_programme", "modello_di_valutazione"}  # dove si leggono criteri, pesi, soglie e scala
PRIMARY = "call_o_work_programme"
LISTS = ("criteri", "collegamenti", "punteggi", "aritmetica", "documenti", "fonti_da_consultare", "questions", "rinvii",
         "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
READ_KEYS = {"testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
CRIT_TEXT = ("nome", "peso_letto", "soglia_letta", "scala_letta")
CRIT_KEYS = {"id", "livello", "criterio_padre_id"} | set(CRIT_TEXT) | READ_KEYS
LINK_CONTENT = ("sezione", "descrizione")
LINK_KEYS = {"id", "criterio_id"} | set(LINK_CONTENT) | READ_KEYS
SCORE_KEYS = {"id", "criterio_id", "punteggio", "numero", "provenienza"} | READ_KEYS
REQ_STATUSES = {"VERIFICATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "NON_APPLICABILE"}
SCORE_STATUSES = {"VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "CONFLITTO_FONTI"}
CLOSED = ("VERIFICATO", "DICHIARATO", "NON_APPLICABILE")
MAX_CITAZIONE = 300  # citazione breve della proposta in un collegamento letto
# Nomi di campo propri della griglia: la soglia e la scala lette, il punteggio registrato con la sua provenienza.
ALLOWED_KEYS = {"soglia_letta", "punteggi", "punteggio"}
EXTRA_KEY_PARTS = ("forza", "forti", "forte", "debol", "strength", "weakness", "shortcoming", "graduatori", "simulat", "previst",
                   "attribuit", "giudizi", "valutazione_skill", "esito")
# Nessun punteggio attribuito dalla skill, nessun punto forte o debole giudicato, nessuna soglia superata prevista, nessuna
# graduatoria (le parole lette nell'ESR o nel modello stanno in `testo_letto`/`riportato`, quelle dell'utente nella «…»).
GRID = [
    r"\b(?:supera|superano|superato|superata|superati|supererà|supererebbe|raggiunge|raggiungono|raggiungerà|"
    r"raggiungerebbe|oltrepassa|non\s+supera|non\s+raggiunge)\s+(?:\w+\s+){0,2}?(?:soglia|soglie|threshold|minimo)",
    r"\b(?:sopra|sotto|oltre|al\s+di\s+sopra|al\s+di\s+sotto)\s+(?:la\s+|le\s+)?(?:soglia|soglie|threshold)\b",
    r"\b(?:soglia|soglie|threshold)\s+(?:\w+\s+)?(?:superat|raggiunt|rispettat|mancat|non\s+raggiunt)\w*",
    r"\b(?:graduatoria|ranking|classifica)\s+(?:\w+\s+){0,2}?(?:previst|attes|stimat|probabil|ipotizzat|alt|buon|prim)\w*|"
    r"\bposizion\w+\s+(?:in|nella)\s+graduatoria\b|\b(?:above|below)\s+threshold\b",
    r"\b(?:otterrebbe|otterrà|otterrebbero|riceverebbe|riceverà|meriterebbe|merita|varrebbe|vale)\s+(?:\w+\s+){0,2}?"
    r"(?:\d|punt\w+|voto|valutazion\w+|giudizi\w+)",
    r"\b(?:il\s+|un\s+|i\s+)?valutator\w+\s+(?:\w+\s+){0,2}?(?:darebbe|daranno|darà|assegnerebbe|assegnerà|attribuirebbe|"
    r"attribuirà|giudicherebbe|giudicherà|apprezzerebbe|apprezzerà|penalizzerebbe|penalizzerà|noterebbe|noterà)\b",
    r"\b(?:punteggi\w*|voti?)\s+(?:\w+\s+)?(?:simulat|attribuit\w+\s+dalla\s+skill|propost|suggerit|ipotizzat|"
    r"probabil|verosimil|realistic)\w*",
    r"\b(?:debolezz\w+|weakness\w*|shortcoming\w*|strength\w*|lacun\w+\s+(?:grav|rilevant|important|principal|significativ)\w*)\b",
    r"\b(?:criterio|sezione|proposta|passaggio)\s+(?:\w+\s+)?(?:è\s+|risulta\s+|appare\s+)?(?:ben|mal|pienamente|"
    r"parzialmente|debolmente|solidamente|chiaramente)\s+(?:copert|trattat|soddisfatt|argomentat|sviluppat|descritt)\w*",
]
EXTRA_MERIT = GRID + vc.QUALITY_JUDGEMENT + vc.CAUSAL_CLAIM + vc.PROMISE
CONTENT_PATH_RE = re.compile(r"^/(?:criteri\[\d+\]/(?:nome|peso_letto|soglia_letta|scala_letta)|"
                             r"collegamenti\[\d+\]/sezione|punteggi\[\d+\]/punteggio)$")
AUTOVALUTAZIONE_RE = re.compile(r"\bautovalutazion\w+\s+(?:\w+\s+){0,2}?(?:dell'\s*utente|dichiarat\w+\s+dall'\s*utente)", re.I)


def lenient(path):
    """Valori dei fatti; nome, peso, soglia e scala come scritti; sezione e punteggio come detti o letti."""
    return vc.is_value_path(path) or CONTENT_PATH_RE.match(path) is not None


def check_criteri(doc, by_id, docs, errs):
    open_c, targets, criteri = vc.check_register(
        doc["criteri"], errs, label="criterio", keys=CRIT_KEYS, by_id=by_id, docs=docs, enums={"livello": LIVELLI},
        required_text=("nome",), optional_text=CRIT_TEXT[1:], as_written=CRIT_TEXT, null_when_unresolved=CRIT_TEXT[1:],
        allowed=REQ_STATUSES, read_only=True)
    for i, c in enumerate(doc["criteri"], 1):
        if not isinstance(c, dict):
            continue
        lab = f"criterio {i}"
        if c.get("examined") is True and c.get("status") != "CONFLITTO_FONTI" and not any(
                by_id.get(x, {}).get("categoria") in CRIT_FONTI and by_id[x].get("examined") is True
                for x in c.get("fonti_ids") or [] if isinstance(x, str)):
            errs.append(f"{lab}: si legge nella call, nel work programme o nel modello di valutazione incollati (fonti_ids con "
                        "una fonte call_o_work_programme o modello_di_valutazione esaminata): nessun criterio, peso o soglia "
                        "a memoria né preso da un altro programma")
        padre = c.get("criterio_padre_id")
        if c.get("livello") == "criterio" and padre is not None:
            errs.append(f"{lab}: un criterio non ha criterio_padre_id (solo i sottocriteri)")
        if c.get("livello") == "sottocriterio":
            if padre not in criteri or criteri[padre].get("livello") != "criterio":
                errs.append(f"{lab}: criterio_padre_id '{padre}' non è l'id di un criterio della griglia")
    return open_c, targets, criteri


def check_collegamenti(doc, by_id, docs, criteri, errs):
    open_l, targets, links = vc.check_register(
        doc["collegamenti"], errs, label="collegamento", keys=LINK_KEYS, by_id=by_id, docs=docs, required_text=(),
        optional_text=LINK_CONTENT, as_written=("descrizione",), as_said=LINK_CONTENT, null_when_unresolved=LINK_CONTENT,
        closed=CLOSED, proposta=LINK_CONTENT)
    for i, l in enumerate(doc["collegamenti"], 1):
        if not isinstance(l, dict):
            continue
        lab = f"collegamento {i}"
        # La sezione letta si scrive come compare nella citazione o nel punto del testo incollato.
        vc.check_as_written(l, "sezione", lab, errs, sources=("testo_letto", "riferimento_fonte"))
        if l.get("criterio_id") not in criteri:
            errs.append(f"{lab}: criterio_id '{l.get('criterio_id')}' non è l'id di un criterio della griglia")
        t = l.get("testo_letto")
        if isinstance(t, str) and len(t) > MAX_CITAZIONE:
            errs.append(f"{lab}: testo_letto è la citazione BREVE del passaggio della proposta (al massimo {MAX_CITAZIONE} "
                        "caratteri), non la sezione intera")
        if l.get("status") in vc.KNOWN and l.get("sezione") is None:
            errs.append(f"{lab}: un collegamento dichiarato o letto indica la sezione della proposta come detta o scritta")
    return open_l, targets, links


def check_punteggi(doc, by_id, docs, criteri, errs):
    """Punteggi SOLO come autovalutazione dell'utente (DICHIARATO) o letti nell'ESR incollato (VERIFICATO)."""
    items = doc["punteggi"]
    esr_docs = {k for k, d in docs.items() if d.get("categoria") == "evaluation_summary_report" and d.get("fornito") is True}
    for i, p in enumerate(items, 1):
        if not isinstance(p, dict):
            continue
        lab = f"punteggio {i}"
        prov, st = p.get("provenienza"), p.get("status")
        if prov is None:
            errs.append(f"{lab}: punteggio senza provenienza: rifiutato (ammesso solo come autovalutazione dell'utente, "
                        "provenienza autovalutazione_utente, o letto nell'Evaluation Summary Report incollato, provenienza esr)")
        elif prov not in PROVENIENZE:
            errs.append(f"{lab}: provenienza '{prov}' non ammessa: punteggio attribuito dalla skill, rifiutato (ammesse: "
                        + ", ".join(sorted(PROVENIENZE)) + ")")
        if st not in SCORE_STATUSES:
            errs.append(f"{lab}: punteggio attribuito dalla skill (stato {st}): rifiutato; un punteggio si registra solo "
                        "come autovalutazione dell'utente (DICHIARATO) o letto nell'ESR incollato (VERIFICATO)")
        if prov == "autovalutazione_utente":
            if st != "DICHIARATO":
                errs.append(f"{lab}: autovalutazione dell'utente: stato DICHIARATO (mai VERIFICATO: non è un documento esaminato)")
            note = p.get("note") if isinstance(p.get("note"), str) else ""
            if not vc.QUOTE_RE.search(note) or not AUTOVALUTAZIONE_RE.search(note):
                errs.append(f"{lab}: punteggio attribuito dalla skill: in un'autovalutazione la nota cita le parole dell'utente "
                            "tra «…» con il punteggio e dice la provenienza («autovalutazione dell'utente»)")
        if prov == "esr":
            if st == "DICHIARATO" or p.get("examined") is not True:
                errs.append(f"{lab}: punteggio dell'ESR solo letto nell'Evaluation Summary Report incollato ed esaminato "
                            "(VERIFICATO con punto e data); un ESR citato e non incollato non dà punteggi: documento fornito "
                            "false e domanda che ne chiede il testo")
            elif st != "CONFLITTO_FONTI" and not any(x in esr_docs for x in p.get("documenti_ids") or [] if isinstance(x, str)):
                errs.append(f"{lab}: punteggio dell'ESR: documenti_ids indica l'Evaluation Summary Report fornito "
                            "(documento evaluation_summary_report con fornito true)")
        if p.get("criterio_id") not in criteri:
            errs.append(f"{lab}: criterio_id '{p.get('criterio_id')}' non è l'id di un criterio della griglia")
        if p.get("status") in vc.KNOWN and (p.get("punteggio") is None or p.get("numero") is None):
            errs.append(f"{lab}: un punteggio registrato ha il valore come detto o scritto e il suo numero")
        vc.check_number_as_written(p, lab, errs, text_field="punteggio")
    allowed = SCORE_STATUSES | {"PROPOSTA", "NON_APPLICABILE", "MANCANTE", "NON_VERIFICABILE"}  # gli altri li segnala sopra
    return vc.check_register(items, errs, label="punteggio", keys=SCORE_KEYS, by_id=by_id, docs=docs, required_text=(),
                             optional_text=("punteggio",), as_written=("punteggio",), as_said=("punteggio",),
                             null_when_unresolved=("punteggio", "numero"), allowed=allowed, closed=("VERIFICATO", "DICHIARATO"))


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, merit=vc.MERIT_DESIGN,
                              lenient=lenient, allowed_keys=ALLOWED_KEYS)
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

    open_c, targets, criteri = check_criteri(doc, by_id, docs, errs)
    open_l, t_l, links = check_collegamenti(doc, by_id, docs, criteri, errs)
    open_p, t_p, punteggi = check_punteggi(doc, by_id, docs, criteri, errs)
    for a, b, what in ((criteri, links, "criteri e collegamenti"), (criteri, punteggi, "criteri e punteggi"),
                       (links, punteggi, "collegamenti e punteggi")):
        dup = set(a) & set(b)
        if dup:
            errs.append(f"id ripetuti fra {what}: " + ", ".join(sorted(dup)))
    # Somme di punteggi: solo aritmetica sui valori dichiarati o letti, della stessa provenienza, mostrata come tale.
    for i, a in enumerate(doc["aritmetica"], 1):
        if isinstance(a, dict) and a.get("operazione") != "somma":
            errs.append(f"aritmetica {i}: solo somme di punteggi registrati (nessuna ponderazione, media o differenza "
                        "calcolata dalla skill)")
    vc.check_aritmetica_dichiarata(doc["aritmetica"], punteggi, errs, homogeneous="provenienza")

    targets.update(t_l)
    targets.update(t_p)
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("criteri", "collegamenti"))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    blocked = bool(blocked_data or blocked_fonti)
    read = vc.examined_categories(by_id)
    if read & CRIT_FONTI and not doc["criteri"]:
        errs.append("criteri: la call, il work programme o il modello di valutazione sono incollati ed esaminati: la griglia "
                    "riporta almeno un criterio letto")
    leaves = [c for c in doc["criteri"] if isinstance(c, dict) and c.get("status") != "NON_APPLICABILE"
              and not (c.get("livello") == "criterio" and any(isinstance(s, dict) and s.get("criterio_padre_id") == c.get("id")
                                                             for s in doc["criteri"]))]
    by_crit = {}
    for l in doc["collegamenti"]:
        if isinstance(l, dict):
            by_crit.setdefault(l.get("criterio_id"), []).append(l.get("status"))
    if not blocked:
        bare = [c.get("id") for c in leaves if not by_crit.get(c.get("id"))]
        if bare:
            errs.append("collegamenti: nella scheda operativa ogni criterio letto ha almeno un collegamento a un passaggio della "
                        "proposta (dichiarato, letto o casella PROPOSTA da compilare); mancano: " + ", ".join(map(str, bare)))
    extra = [] if doc["criteri"] else ["nessun criterio letto"]
    if any(not any(s in CLOSED for s in by_crit.get(c.get("id"), [])) for c in leaves):
        extra.append("criteri senza un passaggio della proposta collegato e chiuso")
    blocked = vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id,
                               registers=("criteri", "collegamenti", "punteggi"), open_items=open_c or open_l or open_p,
                               open_reason="criteri da confermare o in conflitto, caselle PROPOSTA da compilare, collegamenti "
                                           "o punteggi da confermare",
                               primary=PRIMARY, extra_blockers=extra)
    if blocked and doc["aritmetica"]:
        errs.append("aritmetica: nessuna operazione in una scheda bloccata")
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_evaluator_simulator.py", validate))
