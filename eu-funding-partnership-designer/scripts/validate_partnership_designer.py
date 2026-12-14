#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-partnership-designer (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_partnership_designer.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(opportunità, organizzazione) e il progetto come dichiarati o letti, i requisiti di consorzio SOLO letti nei testi della
call incollati ed esaminati (pagina del topic o dell'avviso, call document o regole di partecipazione) con la condizione
come scritta, il registro dei partner (enti e ruoli, mai persone) come dichiarati dall'utente (aperti) o letti nei
documenti forniti (bozza della proposta, lettera di impegno; un record pubblico di progetti passati non conferma
un'adesione), con ruolo, paese e tipo di ente come detti o scritti e la casella PROPOSTA del coordinatore da indicare,
documenti, fonti da consultare per categoria, domande, rinvii e rifiuti, l'esito determinato dalle regole e, in modo
euristico, l'assenza di conclusioni sul consorzio, di soglie a memoria, di giudizi sulla qualità dei partner, di scelte
o raccomandazioni e di dati personali. NON valuta il consorzio e NON verifica che i testi dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-partnership-designer"
FRONT_RE = re.compile(r"\b(frontespizio|copertina|titolo)\b", re.I)
FULL_DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
FATTI = ("opportunita", "organizzazione", "progetto")
ESSENZIALI = ("opportunita", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
TEMI = {"numero_e_composizione", "paesi", "ruoli", "tipo_di_ente", "candidatura_individuale",
        "partner_associati_e_terzi", "altro"}
RUOLI = {"coordinatore", "beneficiario", "entita_affiliata", "partner_associato", "subappaltatore", "altro", None}
TIPI_ENTE = {"universita_o_ricerca", "impresa", "ente_pubblico", "organizzazione_senza_scopo_di_lucro",
             "organizzazione_internazionale", "altro", None}
REQ_STATUSES = {"VERIFICATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "NON_APPLICABILE"}
DOC_CATEGORIE = {"bozza_proposta", "lettera_di_impegno", "record_pubblico", "documento_interno", "altro"}
FONTI = {"pagina_del_topic_o_avviso", "call_document_o_regole_di_partecipazione"}
LISTS = ("requisiti_consorzio", "partner", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered",
         "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
READ_KEYS = {"testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
REQ_KEYS = {"id", "tema", "descrizione", "condizione_come_scritta"} | READ_KEYS
PARTNER_VALUES = ("ruolo", "paese", "tipo_ente", "apporto")
PARTNER_KEYS = {"id", "denominazione"} | set(PARTNER_VALUES) | READ_KEYS
EXTRA_KEY_PARTS = ("referent", "contatt", "email", "mail", "telefon", "persona", "nominativ", "cognom", "affidabil",
                   "qualita", "pertinenz", "coerenz", "copertura", "ammissib", "esito", "quota", "budget")
# Conclusioni sul consorzio e giudizi sui partner (la condizione letta resta in `condizione_come_scritta`).
CONSORTIUM_CLAIM = [
    r"\b(?:consorzio|partenariato|partnership|composizione)\s+(?:\w+\s+){0,2}?(?:è|sono|risulta|risultano|appare|sarebbe|"
    r"sarà)\s+(?:non\s+)?(?:ammissibil|complet|valid|conform|adeguat|sufficient|regolar|in\s+regola|equilibrat|"
    r"bilanciat|forte|solid)\w*",
    r"\b(?:copre|coprono|soddisfa|soddisfano|rispetta|rispettano|raggiunge|raggiungono)\s+(?:già\s+|pienamente\s+)?"
    r"(?:il|i|la|le|tutti\s+i)\s+(?:requisit\w+|minim\w+|vincol\w+|numero)",
    r"\bpartner\s+(?:\w+\s+)?(?:ideal\w*|affidabil\w*|forte|fort[ie]|eccellent\w*|strategic\w*|perfett\w*|di\s+qualità)\b",
    r"\b(?:manca|mancano|serve|servono|occorre|occorrono)\s+(?:ancora\s+)?(?:un|una|uno|due|tre|\d+)\s+(?:partner|"
    r"paes[ei]|ent[ei]|beneficiar\w+)",
]
EXTRA_MERIT = CONSORTIUM_CLAIM + vc.CHOICE_CLAIM + vc.QUALITY_JUDGEMENT + vc.CALL_STATUS_CLAIM + vc.PROMISE
LENIENT_RE = re.compile(r"^/(?:requisiti_consorzio\[\d+\]/condizione_come_scritta|partner\[\d+\]/(?:denominazione|paese|"
                        r"apporto))$")


def lenient(path):
    """Valori dei fatti; condizione del requisito come scritta; denominazione, paese e apporto del partner come detti."""
    return vc.is_value_path(path) or LENIENT_RE.match(path) is not None


def threshold_memory(path, s):
    """Soglie di consorzio («almeno tre partner», «minimo due paesi») fuori dalla condizione come scritta, dai campi di
    fonte e dalle citazioni dell'utente: la skill non scrive soglie a memoria."""
    if lenient(path):
        return None
    t = vc.strip_user_quotes(s)
    if any(re.search(rx, t, re.I) for rx in vc.THRESHOLD_MEMORY):
        return (f"soglia di consorzio fuori dalla condizione come scritta (a memoria?) in {path}: '{s[:60]}' (la soglia si "
                "legge in testo_letto e si riporta in condizione_come_scritta)")
    return None


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, lenient=lenient,
                              extra_text_checks=[threshold_memory, vc.check_person_titles])
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.EU_SKILLS if skills is None else set(skills)) - {SELF}
    for k in FATTI:
        if not vc.check_fact(doc[k], k, errs, identity=(k in ("opportunita", "progetto"))):
            return errs
    st = {k: doc[k].get("status") for k in FATTI}
    # Seconda prova cieca UE, Tema 9: il titolo letto nel frontespizio di una bozza datata identifica il progetto
    # (VERIFICATO, come `opportunita` dal titolo): una sola forma, non DA_CONFERMARE.
    pr = doc["progetto"]
    pr_text = " ".join(t for t in (pr.get("source_ref"), pr.get("note")) if isinstance(t, str))
    if (pr.get("status") == "DA_CONFERMARE" and pr.get("examined") is True and FRONT_RE.search(pr_text)
            and (vc.source_date_kind(pr.get("data_fonte")) == "full" or FULL_DATE_RE.search(pr.get("source_ref") or ""))):
        errs.append("progetto: il titolo letto nel frontespizio di una bozza datata identifica il progetto: VERIFICATO con il "
                    "titolo come scritto e source_ref al frontespizio, non DA_CONFERMARE")
    by_id = vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)
    docs = vc.doc_index(doc["documenti"])

    # Requisiti di consorzio: solo letti nei testi della call, con la condizione come scritta.
    open_r, targets, _ = vc.check_register(
        doc["requisiti_consorzio"], errs, label="requisito", keys=REQ_KEYS, by_id=by_id, docs=docs,
        enums={"tema": TEMI}, required_text=("descrizione",), optional_text=("condizione_come_scritta",),
        as_written=("condizione_come_scritta", "descrizione"), null_when_unresolved=("condizione_come_scritta",),
        allowed=REQ_STATUSES, read_only=True, conflict_form=True)
    for i, r in enumerate(doc["requisiti_consorzio"], 1):
        if not isinstance(r, dict):
            continue
        if r.get("examined") is True and r.get("status") != "CONFLITTO_FONTI" and not any(
                by_id.get(x, {}).get("examined") is True for x in r.get("fonti_ids") or [] if isinstance(x, str)):
            errs.append(f"requisito {i}: un requisito di consorzio si legge nei testi della call incollati (fonti_ids con "
                        "una fonte esaminata), non in un documento dell'utente")
        if r.get("status") == "VERIFICATO" and vc.is_placeholder(r.get("condizione_come_scritta")):
            errs.append(f"requisito {i}: condizione_come_scritta reale richiesta in un requisito letto")

    # Partner: enti e ruoli dichiarati (aperti) o letti in un documento fornito; casella PROPOSTA del coordinatore.
    open_p, t_p, partner = vc.check_register(
        doc["partner"], errs, label="partner", keys=PARTNER_KEYS, by_id=by_id, docs=docs,
        enums={"ruolo": RUOLI, "tipo_ente": TIPI_ENTE}, required_text=("denominazione",),
        optional_text=("paese", "apporto"), as_written=("denominazione", "paese", "apporto"),
        as_said=("denominazione", "paese", "apporto"), null_when_unresolved=PARTNER_VALUES,
        proposta=("denominazione", "paese", "tipo_ente", "apporto"), conflict_form=True)
    vc.check_proposta_slots(doc["partner"], errs, label="partner", field="ruolo", mandatory=("coordinatore",))
    targets.update({k: v for k, v in t_p.items() if v != "PROPOSTA"})
    seen = {}
    for i, p in enumerate(doc["partner"], 1):
        if not isinstance(p, dict):
            continue
        lab = f"partner {i}"
        if p.get("status") == "PROPOSTA":
            continue
        dids = [x for x in p.get("documenti_ids") or [] if isinstance(x, str) and docs.get(x, {}).get("examined") is True]
        if p.get("examined") is True and p.get("status") != "CONFLITTO_FONTI":
            if not dids:
                errs.append(f"{lab}: un partner letto si legge in un documento fornito (bozza della proposta, lettera di "
                            "impegno), non nei testi della call")
            elif p.get("status") == "VERIFICATO" and all(docs[x].get("categoria") == "record_pubblico" for x in dids):
                errs.append(f"{lab}: un record pubblico di progetti passati non conferma un'adesione: al massimo "
                            "DA_CONFERMARE con nota, finché l'utente non fornisce la bozza o la lettera di impegno")
        if isinstance(p.get("denominazione"), str) and p["denominazione"].strip():
            key = " ".join(p["denominazione"].lower().split())
            if key in seen:
                errs.append(f"{lab}: stessa denominazione del partner {seen[key]}: un ente, una voce")
            seen.setdefault(key, i)

    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("requisiti_consorzio", "partner"),
                       slots=True)
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    if vc.examined_categories(by_id) and not doc["requisiti_consorzio"] and not (blocked_data or blocked_fonti):
        errs.append("requisiti_consorzio: un testo della call è incollato ed esaminato: la scheda riporta almeno un "
                    "requisito di consorzio letto (anche sulla candidatura individuale) o l'utente dichiara NON_APPLICABILE "
                    "la fonte")
    extra = [] if any(isinstance(p, dict) and p.get("status") != "PROPOSTA" for p in doc["partner"]) else \
        ["nessun partner dichiarato o letto"]
    vc.outcome_rules(doc, errs, subject_scope=True,
                     facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id,
                     registers=("requisiti_consorzio", "partner"), open_items=open_r or open_p,
                     open_reason="requisiti da confermare o in conflitto, partner dichiarati e non letti, casella del "
                                 "coordinatore da indicare", extra_blockers=extra)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_partnership_designer.py", validate))
