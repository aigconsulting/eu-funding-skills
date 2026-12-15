#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-hierarchy (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_hierarchy.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, il dato essenziale (punto
di ingresso: priorità, programma, work programme, call, topic o avviso) e gli altri fatti (periodo, modalità di
gestione) come dichiarati o letti, il registro dei livelli (QFP, programma, work programme, call, topic, programma
nazionale o regionale, avviso…) con denominazione e codice SOLO come letti nei testi incollati ed esaminati o come detti
dall'utente (aperti finché non si leggono), le caselle PROPOSTA della skill per i livelli della catena di metodo propria
della modalità di gestione dichiarata o letta (struttura senza contenuto), i nessi fra livelli come letti o dichiarati,
documenti, fonti da consultare per categoria, domande, rinvii e rifiuti, l'esito determinato dalle regole e, in modo
euristico, l'assenza di importi, scadenze, basi giuridiche e collegamenti scritti a memoria. NON valuta la gerarchia e
NON verifica che i testi dicano quanto riportato.
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-hierarchy"
FATTI = ("oggetto", "periodo", "modalita_gestione")
ESSENZIALI = ("oggetto",)  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
MODALITA = {"diretta", "concorrente", "indiretta"}
LIVELLI = {"priorita_politica", "qfp", "programma", "piano_strategico", "pilastro_o_cluster", "work_programme",
           "destination", "call", "topic", "accordo_di_partenariato", "programma_nazionale_o_regionale",
           "priorita_o_obiettivo_specifico", "avviso", "altro"}
# Catena di metodo per modalità di gestione (struttura proposta dalla skill, non un fatto): caselle PROPOSTA ammesse solo
# per questi livelli, uno per livello, se il registro non ne ha già una voce.
CATENE = {"diretta": ("programma", "work_programme", "call", "topic"),
          "concorrente": ("programma", "programma_nazionale_o_regionale", "avviso"),
          "indiretta": ("programma", "avviso")}
RELAZIONI = {"parte_di", "attua", "pubblicato_nell_ambito_di", "indirizza", "finanziato_da", "allineamento_dichiarato",
             "altro", None}
DOC_CATEGORIE = {"documento_interno", "altro"}
FONTI = {"atto_o_programma", "work_programme_o_documento_di_attuazione", "pagina_call_o_avviso"}
LISTS = ("livelli", "nessi", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
READ_KEYS = {"testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
LIV_CONTENT = ("denominazione", "codice", "descrizione")
LIV_KEYS = {"id", "livello"} | set(LIV_CONTENT) | READ_KEYS
NESSO_KEYS = {"id", "da_id", "a_id", "relazione", "descrizione"} | READ_KEYS
EXTRA_KEY_PARTS = ("dotazion", "importo", "budget", "scadenz", "stato_call", "apert", "gerarchia_formale")
# Collegamenti formali dati per certi dalla skill («è parte del», «attua il») fuori dalle parole lette.
LINK_CLAIM = [
    r"\b(?:è|sono|risulta|risultano|sarebbe|sarebbero)\s+(?:parte|figli\w*|sottolivell\w+|articolazion\w+)\s+(?:del|della|"
    r"dello|dell'|dei|delle)\b",
    r"\b(?:discende|discendono|deriva|derivano)\s+(?:direttamente\s+)?(?:dal|dalla|dallo|dall'|dai|dalle)\b",
]
EXTRA_MERIT = LINK_CLAIM + vc.BUDGET_MEMORY + vc.CALL_STATUS_CLAIM + vc.TIME_FORECAST + vc.PROMISE


def lenient(path):
    """Valori dei fatti; denominazione e codice del livello come scritti o detti."""
    return vc.is_value_path(path) or (path.startswith("/livelli[") and path.endswith(("/denominazione", "/codice")))


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, lenient=lenient)
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.EU_SKILLS if skills is None else set(skills)) - {SELF}
    for k in FATTI:
        enum = MODALITA if k == "modalita_gestione" else None
        if not vc.check_fact(doc[k], k, errs, enum=enum, identity=(k == "oggetto")):
            return errs
    st = {k: doc[k].get("status") for k in FATTI}
    vc.check_period_not_doc_date(doc["periodo"], "periodo", errs)  # Seconda prova cieca UE, Tema 9
    by_id = vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)
    docs = vc.doc_index(doc["documenti"])

    open_l, targets, livelli = vc.check_register(
        doc["livelli"], errs, label="livello", keys=LIV_KEYS, by_id=by_id, docs=docs, enums={"livello": LIVELLI},
        required_text=(), optional_text=LIV_CONTENT, as_written=LIV_CONTENT, as_said=LIV_CONTENT,
        null_when_unresolved=("descrizione",), proposta=LIV_CONTENT, conflict_form=True)
    vc.check_title_or_code(doc["livelli"], "livello", errs, title="denominazione")
    mod = doc["modalita_gestione"].get("value") if st["modalita_gestione"] in vc.KNOWN else None
    operative = not any(vc.blocked_by(st, ESSENZIALI))  # seconda prova cieca, Tema 5: caselle deterministiche
    vc.check_proposta_slots(doc["livelli"], errs, label="livello", field="livello", mandatory=CATENE.get(mod, ()),
                            required=operative)

    open_n, t_n, nessi = vc.check_register(
        doc["nessi"], errs, label="nesso", keys=NESSO_KEYS, by_id=by_id, docs=docs, enums={"relazione": RELAZIONI},
        required_text=(), optional_text=("descrizione",), as_written=("descrizione",), as_said=("descrizione",),
        null_when_unresolved=("relazione", "descrizione"), conflict_form=True)
    for i, n in enumerate(doc["nessi"], 1):
        if not isinstance(n, dict):
            continue
        lab = f"nesso {i}"
        for f in ("da_id", "a_id"):
            it = livelli.get(n.get(f))
            if it is None:
                errs.append(f"{lab}: {f} '{n.get(f)}' non è l'id di un livello del registro")
            elif it.get("status") == "PROPOSTA":
                errs.append(f"{lab}: {f} '{n.get(f)}' è una casella PROPOSTA: un nesso letto o dichiarato collega livelli "
                            "letti o dichiarati")
        if n.get("da_id") == n.get("a_id"):
            errs.append(f"{lab}: un nesso collega due livelli diversi")
        if n.get("status") in vc.KNOWN and n.get("relazione") is None:
            errs.append(f"{lab}: un nesso letto o dichiarato riporta la relazione (come scritta o detta)")
        if n.get("relazione") == "allineamento_dichiarato" and n.get("status") == "VERIFICATO":
            errs.append(f"{lab}: «allineamento_dichiarato» è la relazione detta dall'utente (DICHIARATO); un nesso letto nel "
                        "testo usa la relazione scritta")
    vc.check_links_when_pair_changes(doc["nessi"], livelli, "nesso", errs, kind="livello")  # seconda prova cieca UE, Tema 10
    dup = set(livelli) & set(nessi)
    if dup:
        errs.append("id ripetuti fra livelli e nessi: " + ", ".join(sorted(dup)))

    targets.update(t_n)
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("livelli",), slots=True)
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    blocked_data, blocked_fonti = vc.blocked_by(st, ESSENZIALI)
    if vc.examined_categories(by_id) and not any(isinstance(l, dict) and l.get("status") != "PROPOSTA"
                                                 for l in doc["livelli"]) and not (blocked_data or blocked_fonti):
        errs.append("livelli: un testo è incollato ed esaminato: il registro riporta almeno un livello letto (o l'utente "
                    "dichiara NON_APPLICABILE la fonte)")
    extra = [] if doc["livelli"] else ["nessun livello letto o dichiarato"]
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id,
                     registers=("livelli", "nessi"), open_items=open_l or open_n,
                     open_reason="livelli dichiarati e non letti, caselle PROPOSTA da leggere, nessi da confermare o in "
                                 "conflitto", extra_blockers=extra)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_hierarchy.py", validate))
