#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-institutional-framework (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_institutional_framework.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, il dato essenziale
(oggetto della richiesta: soggetto, processo o nesso istituzionale) e il periodo di riferimento come dichiarati o letti,
il registro dei soggetti (istituzioni, organi, direzioni generali, agenzie, autorità) SOLO come letti nei testi incollati
ed esaminati (atto istitutivo o di delega, pagina istituzionale o organigramma, atto del programma) o come nominati
dall'utente (aperti finché non si leggono), i nessi fra soggetti come letti o dichiarati (nessuna casella PROPOSTA:
il registro non ha voci obbligatorie), documenti, fonti da consultare per categoria,
domande, rinvii e rifiuti, l'esito determinato dalle regole e, in modo euristico, l'assenza di competenze, mandati,
basi giuridiche e importi di bilancio scritti a memoria. NON valuta il quadro istituzionale e NON verifica che i testi
dicano quanto riportato.
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-institutional-framework"
FATTI = ("oggetto", "periodo")
ESSENZIALI = ("oggetto",)  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
TIPI = {"istituzione", "organo_consultivo", "direzione_generale", "agenzia_esecutiva", "agenzia_decentrata",
        "altro_organismo_ue", "autorita_nazionale_o_regionale", "organismo_attuatore", "altro", None}
RELAZIONI = {"propone", "adotta", "dipende_da", "delega_a", "gestisce", "attua", "controlla", "consulta", "altro", None}
DOC_CATEGORIE = {"documento_interno", "altro"}
FONTI = {"atto_istitutivo", "pagina_istituzionale", "atto_del_programma"}
LISTS = ("soggetti", "nessi", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
READ_KEYS = {"testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
SOG_KEYS = {"id", "nome", "tipo", "descrizione"} | READ_KEYS
NESSO_CONTENT = ("relazione", "descrizione")
NESSO_KEYS = {"id", "da_id", "a_id"} | set(NESSO_CONTENT) | READ_KEYS
EXTRA_KEY_PARTS = ("competenz", "potere", "mandato_attribuit", "dotazion", "bilancio_ue", "importo", "budget")
# Competenze, poteri e mandati attribuiti dalla skill (si leggono nel testo incollato, in `testo_letto`).
INSTITUTION_CLAIM = [
    r"\b(?:è|sono|risulta|risultano|sarebbe|sarebbero)\s+(?:l'|il|la|lo|i|le|gli)?\s*(?:unic\w+\s+|sol\w+\s+)?"
    r"(?:competent\w+|responsabil\w+|titolar\w+|incaricat\w+)\b",
    r"\b(?:ha|hanno|avrebbe|avrebbero)\s+(?:il\s+|la\s+)?(?:potere|competenza|mandato|compito|facoltà)\s+di\b",
    # «decide» come affermazione della skill; la negazione esplicita («la skill non decide quale testo prevale», formula
    # della SKILL per CONFLITTO_FONTI) è ammessa (seconda prova cieca, Tema 6).
    r"(?<!\bnon )\b(?:decide|decidono)\b|\b(?:gestisce\s+tutt\w+|approva\s+(?:il|i)\s+(?:bilanci\w+|finanziament\w+))\b",
]
EXTRA_MERIT = INSTITUTION_CLAIM + vc.BUDGET_MEMORY + vc.LEGAL_READING + vc.PROMISE
# `tipo` come qualificato nel testo letto o dall'utente (seconda prova cieca, Tema 7): parole che lo qualificano nel nome
# come scritto («Agenzia esecutiva Esempio»), nel testo letto o nella citazione dell'utente (euristico); mai per somiglianza
# del nome (la Commissione non è «istituzione» se il testo incollato non lo scrive).
TIPO_TEXT = {"istituzione": r"\bistituzion\w*|\binstitutions?\b",
             "organo_consultivo": r"\borgan\w+\s+consultiv\w+|\badvisory\s+bod\w+|\bcomitat\w+|\bcommittee\b",
             "direzione_generale": r"\bdirezion\w+\s+general\w+|\bDG\b|\bdirectorate[-\s]general\b",
             "agenzia_esecutiva": r"\bagenzi\w+\s+esecutiv\w+|\bexecutive\s+agenc\w+",
             "agenzia_decentrata": r"\bagenzi\w+\s+decentrat\w+|\bdecentrali[sz]ed\s+agenc\w+|\bagenzi\w+\s+dell'unione\b",
             "autorita_nazionale_o_regionale": r"\bautorit\w+|\bauthorit\w+",
             "organismo_attuatore": r"\borganism\w+\s+(?:attuator\w+|intermedi\w+|di\s+attuazione)|\bimplementing\s+bod\w+"}


def lenient(path):
    """Valori dei fatti; nome del soggetto come scritto o detto."""
    return vc.is_value_path(path) or (path.startswith("/soggetti[") and path.endswith("/nome"))


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, lenient=lenient)
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.EU_SKILLS if skills is None else set(skills)) - {SELF}
    for k in FATTI:
        if not vc.check_fact(doc[k], k, errs, identity=(k == "oggetto")):
            return errs
    st = {k: doc[k].get("status") for k in FATTI}
    vc.check_period_not_doc_date(doc["periodo"], "periodo", errs)  # Seconda prova cieca UE, Tema 9
    by_id = vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)
    docs = vc.doc_index(doc["documenti"])

    # Soggetti: letti nei testi incollati (chiusi) o nominati dall'utente (aperti finché non si leggono).
    open_s, targets, soggetti = vc.check_register(
        doc["soggetti"], errs, label="soggetto", keys=SOG_KEYS, by_id=by_id, docs=docs, enums={"tipo": TIPI},
        required_text=("nome", "descrizione"), as_written=("descrizione",), as_said=("descrizione",),
        null_when_unresolved=("tipo", "descrizione"), conflict_form=True)
    for i, s in enumerate(doc["soggetti"], 1):
        rx = TIPO_TEXT.get(s.get("tipo")) if isinstance(s, dict) else None
        if not rx or s.get("status") == "CONFLITTO_FONTI":
            continue
        said = " ".join(vc.QUOTE_RE.findall(s.get("note") or "")) if s.get("examined") is not True else ""
        if not vc.re.search(rx, " ".join(x for x in (s.get("nome"), s.get("testo_letto"), said) if isinstance(x, str)),
                            vc.re.I):
            errs.append(f"soggetto {i}: tipo '{s['tipo']}' non qualificato nel nome come scritto, nel testo letto né "
                        "dall'utente: come qualificato nel testo o detto, altrimenti null; mai per somiglianza del nome "
                        "(«Commissione» non dice «istituzione»)")
    # Nessi: letti o dichiarati (nessuna casella PROPOSTA).
    open_n, t_n, nessi = vc.check_register(
        doc["nessi"], errs, label="nesso", keys=NESSO_KEYS, by_id=by_id, docs=docs, enums={"relazione": RELAZIONI},
        required_text=(), optional_text=("descrizione",), as_written=("descrizione",), as_said=("descrizione",),
        null_when_unresolved=NESSO_CONTENT, proposta=NESSO_CONTENT, conflict_form=True)
    for i, n in enumerate(doc["nessi"], 1):
        if not isinstance(n, dict):
            continue
        lab = f"nesso {i}"
        for f in ("da_id", "a_id"):
            if n.get(f) not in soggetti:
                errs.append(f"{lab}: {f} '{n.get(f)}' non è l'id di un soggetto del registro")
        if n.get("da_id") == n.get("a_id"):
            errs.append(f"{lab}: un nesso collega due soggetti diversi")
        if n.get("status") in vc.KNOWN and n.get("relazione") is None:
            errs.append(f"{lab}: un nesso letto o dichiarato riporta la relazione (come scritta o detta)")
    # Seconda prova cieca, Tema 5: il registro non ha soggetti né nessi obbligatori, quindi nessuna casella PROPOSTA
    # (regola deterministica: un nesso che manca si chiede con una domanda sul testo).
    vc.check_proposta_slots(doc["nessi"], errs, label="nesso", field="relazione")
    vc.check_links_when_pair_changes(doc["nessi"], soggetti, "nesso", errs, kind="tipo")  # seconda prova cieca UE, Tema 10
    dup = set(soggetti) & set(nessi)
    if dup:
        errs.append("id ripetuti fra soggetti e nessi: " + ", ".join(sorted(dup)))

    targets.update(t_n)
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("soggetti",))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    if vc.examined_categories(by_id) and not doc["soggetti"] and not (blocked_data or blocked_fonti):
        errs.append("soggetti: un testo è incollato ed esaminato: il registro riporta almeno un soggetto letto (o l'utente "
                    "dichiara NON_APPLICABILE la fonte che non ne nomina)")
    extra = [] if doc["soggetti"] else ["nessun soggetto letto o nominato"]
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id,
                     registers=("soggetti", "nessi"), open_items=open_s or open_n,
                     open_reason="soggetti nominati e non letti, nessi da confermare o in conflitto",
                     extra_blockers=extra)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_institutional_framework.py", validate))
