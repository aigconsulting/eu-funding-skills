#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-ethics-assessment (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_ethics_assessment.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto, organizzazione), le domande della self-assessment etica SOLO lette nel modulo, nella guida o nella call
incollati ed esaminati (con le evidenze richieste come scritte), le risposte dell'utente come DICHIARATE (o lette
nell'autovalutazione compilata fornita), una per domanda letta, i documenti di evidenza (pareri di comitato,
autorizzazioni, moduli di consenso: citati e non forniti mai VERIFICATO), fonti da consultare per categoria, domande,
rinvii e rifiuti, l'esito determinato dalle regole e, in modo euristico, l'assenza di giudizi etici, di conclusioni
«nessuna questione etica», di pareri o autorizzazioni dati per ottenuti e di promesse. NON valuta il progetto e NON
verifica che i testi dicano quanto riportato.
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-ethics-assessment"
FATTI = ("progetto", "organizzazione")
ESSENZIALI = ("progetto", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
AREE = {"persone", "embrioni_e_cellule_umane", "dati_personali", "animali", "paesi_terzi",
        "ambiente_salute_e_sicurezza", "intelligenza_artificiale", "uso_improprio", "altro"}
READ_STATUSES = {"VERIFICATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "NON_APPLICABILE"}
DOC_CATEGORIE = {"autovalutazione_compilata", "parere_comitato_etico", "autorizzazione", "modulo_di_consenso",
                 "documento_interno", "altro"}
FONTI = {"modulo_autovalutazione", "guida_etica", "call_o_avviso"}
PRIMARY = "modulo_autovalutazione"
LISTS = ("domande_modulo", "risposte", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered",
         "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
DOM_KEYS = {"id", "area", "descrizione", "evidenze_richieste", "testo_letto", "riferimento_fonte", "fonti_ids",
            "documenti_ids"} | vc.META
RISP_KEYS = {"id", "domanda_id", "risposta", "testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
EXTRA_KEY_PARTS = ("accettabil", "rischio_etic", "esito_etic", "giudizio_etic", "nessuna_questione", "approvat",
                   "autorizzat", "ottenut", "valutazione_etic")
# Nessun giudizio etico, nessuna conclusione «nessuna questione etica», nessun parere o autorizzazione dato per ottenuto
# (la descrizione neutra di un documento, «parere del comitato etico», non è una conclusione).
ETHICS_CONCLUSION = [
    r"\b(?:nessun\w*|alcun\w*|assenza\s+di|senza|non\s+(?:ci\s+sono|esistono|sussistono|emergono|present\w+|solleva\w*))"
    r"\s+(?:\w+\s+)?(?:questioni|questione|problemi|problema|criticità|rischi|rischio|profili|implicazioni|aspetti)\s+"
    r"etic\w+",
    r"\b(?:questioni|questione|problemi|criticità|profili|implicazioni)\s+etic\w+\s+(?:\w+\s+)?(?:assent\w+|esclus\w+|"
    r"risolt\w+|superat\w+|gestit\w+|trascurabil\w+|minim\w+)",
    r"\beticamente\s+\w+|\b(?:progetto|ricerca|attività|metodologia|studio)\s+(?:\w+\s+)?(?:è\s+|risulta\s+|appare\s+)?"
    r"etic\w+\b",
    r"\b(?:parer\w+|autorizzazion\w+|approvazion\w+|nulla\s+osta|via\s+libera)\s+(?:\w+\s+){0,4}?(?:ottenut\w+|"
    r"acquisit\w+|rilasciat\w+|concess\w+|positiv\w+|già\s+in\s+mano)",
    r"\bcomitat\w+\s+etic\w+\s+(?:ha|hanno)\s+(?:già\s+)?(?:approvat\w+|autorizzat\w+|espress\w+|rilasciat\w+)",
    r"\bconsens\w+\s+(?:informat\w+\s+)?(?:è\s+|risulta\s+|appare\s+)?(?:valid\w+|sufficient\w+|corrett\w+|libero\s+e\s+"
    r"valido)",
    r"\b(?:non\s+)?(?:serve|servono|richiede|richiedono)\s+(?:il\s+|un\s+|l'\s*|alcun\s+)?(?:parer\w+|autorizzazion\w+|"
    r"approvazion\w+)",
    r"\b(?:esent\w+|esonerat\w+)\s+(?:dal|dalla|dall'|da)\s*(?:parer\w+|autorizzazion\w+|valutazion\w+|revision\w+)",
]
EXTRA_MERIT = ETHICS_CONCLUSION + vc.LEGAL_READING + vc.PROMISE


def lenient(path):
    """Valori dei fatti, risposte come dichiarate o scritte, evidenze richieste come lette."""
    return vc.is_value_path(path) or path.endswith(("/risposta", "/evidenze_richieste"))


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, lenient=lenient)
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

    # Domande del modulo: solo lette (mai a memoria), con le evidenze richieste come scritte.
    open_d, targets, domande = vc.check_register(
        doc["domande_modulo"], errs, label="domanda del modulo", keys=DOM_KEYS, by_id=by_id, docs=docs,
        enums={"area": AREE}, optional_text=("evidenze_richieste",), read_only_fields=("evidenze_richieste",),
        as_written=("evidenze_richieste",), null_when_unresolved=("evidenze_richieste",), allowed=READ_STATUSES,
        read_only=True)

    # Risposte: come dichiarate dall'utente (la sua dichiarazione è la risposta) o lette nell'autovalutazione compilata.
    open_a, t_a, _ = vc.check_register(
        doc["risposte"], errs, label="risposta", keys=RISP_KEYS, by_id=by_id, docs=docs, required_text=(),
        optional_text=("risposta",), as_written=("risposta",), null_when_unresolved=("risposta",),
        closed=("VERIFICATO", "DICHIARATO", "NON_APPLICABILE"))
    targets.update(t_a)
    answered = set()
    for i, a in enumerate(doc["risposte"], 1):
        if not isinstance(a, dict):
            continue
        lab = f"risposta {i}"
        dom = a.get("domanda_id")
        if dom not in domande:
            errs.append(f"{lab}: domanda_id '{dom}' non è l'id di una domanda letta nel modulo (le domande non si scrivono "
                        "a memoria)")
        elif dom in answered:
            errs.append(f"{lab}: la domanda '{dom}' ha già una risposta (una risposta per domanda)")
        answered.add(dom)
        if a.get("status") in vc.KNOWN and a.get("risposta") is None:
            errs.append(f"{lab}: {a.get('status')} richiede la risposta come dichiarata o scritta")
    unanswered = [d for d, it in domande.items() if d not in answered and it.get("status") != "NON_APPLICABILE"]
    for d in unanswered:
        targets[d] = "MANCANTE"  # la risposta alla domanda letta manca: una domanda all'utente può chiederla

    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc,
                       sections=("domande_modulo", "risposte"))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    if PRIMARY in vc.examined_categories(by_id) and not doc["domande_modulo"]:
        errs.append("domande_modulo: il modulo di autovalutazione è incollato ed esaminato: la scheda riporta almeno una "
                    "domanda letta")
    extra = ["domande lette senza risposta: " + ", ".join(sorted(unanswered))] if unanswered else []
    if not doc["domande_modulo"]:
        extra.append("nessuna domanda del modulo letta")
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id,
                     registers=("domande_modulo", "risposte"), open_items=open_d or open_a,
                     open_reason="domande del modulo da confermare o in conflitto, risposte da confermare",
                     primary=PRIMARY, extra_blockers=extra)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_ethics_assessment.py", validate))
