#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-dnsh-checker (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_dnsh_checker.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto, call_o_misura), le regole DNSH SOLO lette nei testi incollati ed esaminati (call o avviso, guida DNSH del
programma o della misura, modello di autovalutazione), il registro dei sei obiettivi ambientali con quanto l'utente
dichiara o quanto si legge nell'autovalutazione e nelle evidenze fornite (un obiettivo per voce, tutti e sei nella scheda
operativa; un obiettivo senza dichiarazione né testo resta MANCANTE), il collegamento neutro fra un obiettivo e le regole
lette, documenti, fonti da consultare per categoria, domande, rinvii e rifiuti, l'esito determinato dalle regole e, in
modo euristico, l'assenza di conclusioni sul rispetto del DNSH, di giudizi di danno significativo, di criteri tecnici di
vaglio a memoria, di classificazioni di tassonomia e di giudizi sulle evidenze. NON valuta il progetto e NON verifica che
i testi dicano quanto riportato.
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-dnsh-checker"
FATTI = ("progetto", "call_o_misura")
ESSENZIALI = ("progetto", "call_o_misura")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
# I sei obiettivi ambientali: etichette di lavoro del registro (una voce per obiettivo), non criteri.
OBIETTIVI = ("mitigazione_dei_cambiamenti_climatici", "adattamento_ai_cambiamenti_climatici",
             "acque_e_risorse_marine", "economia_circolare", "prevenzione_e_riduzione_inquinamento",
             "biodiversita_ed_ecosistemi")
TEMI = {"principio_dnsh", "autovalutazione", "evidenze_richieste", "criteri_letti", "altro"}
RULE_STATUSES = {"VERIFICATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "NON_APPLICABILE"}
DOC_CATEGORIE = {"autovalutazione_compilata", "evidenza_ambientale", "documento_interno", "altro"}
FONTI = {"call_o_avviso", "guida_dnsh", "modello_autovalutazione"}
PRIMARY = "call_o_avviso"
LISTS = ("regole", "obiettivi", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
RULE_KEYS = {"id", "tema", "descrizione", "testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
OBJ_KEYS = {"id", "obiettivo", "descrizione", "evidenze_indicate", "regole_ids", "testo_letto", "riferimento_fonte",
            "fonti_ids", "documenti_ids"} | vc.META
EXTRA_KEY_PARTS = ("dann", "tassonom", "allineament", "contributo_sostanziale", "rispetto_dnsh", "dnsh_rispett",
                   "esito_dnsh", "sufficien", "pertinenz")
# Nessuna conclusione sul DNSH: rispetto del principio, danno significativo, tassonomia, contributo sostanziale, giudizio
# sulle evidenze o sulle misure di mitigazione (la descrizione neutra di una regola letta non è una conclusione).
DNSH_CONCLUSION = [
    # forme finite (il progetto «rispetta»): l'infinito nella descrizione neutra di una regola letta resta ammesso
    r"\b(?:rispetta|rispettano|rispettate|rispettiamo|rispetterà|rispetteranno|soddisfa|soddisfano|supera|superano|"
    r"viola|violano)\s+(?:pienamente\s+)?(?:il\s+)?(?:principio\s+)?"
    r"(?:dnsh|do\s+no\s+significant\s+harm)\b",
    r"\b(?:dnsh|do\s+no\s+significant\s+harm)\s+(?:è\s+|risulta\s+|appare\s+)?(?:non\s+)?(?:rispettat\w+|soddisfatt\w+|"
    r"garantit\w+|assicurat\w+|superat\w+|dimostrat\w+|ok|compliant)\b",
    r"\b(?:non\s+)?(?:arreca\w*|arrech\w+|causa\w*|provoca\w*|comporta\w*|determina\w*)\s+(?:alcun\s+|un\s+)?"
    r"dann\w+\s+significativ\w+",
    r"\b(?:nessun|alcun|assenza\s+di|senza)\s+dann\w+\s+significativ\w+",
    r"\bdann\w+\s+significativ\w+\s+(?:è\s+|risulta\s+|appare\s+)?(?:esclus\w+|assent\w+|evitat\w+|present\w+|"
    r"accertat\w+|probabil\w+|improbabil\w+|nullo|trascurabil\w+)",
    r"\b(?:allineat\w+|non\s+allineat\w+|ammissibil\w+|eleggibil\w+|eligible)\s+(?:alla\s+|rispetto\s+alla\s+)?"
    r"tassonomi\w+",
    r"\btassonomi\w+\s+(?:è\s+|risulta\s+)?(?:non\s+)?(?:applicabil\w+|soddisfatt\w+|rispettat\w+)",
    r"\bcontribut\w+\s+sostanzial\w+\s+(?:è\s+|risulta\s+)?(?:dimostrat\w+|present\w+|assent\w+|riconosciut\w+|"
    r"accertat\w+|garantit\w+)",
    r"\b(?:evidenz\w+|misur\w+|mitigazion\w+|autovalutazion\w+)\s+(?:di\s+\w+\s+)?(?:è\s+|sono\s+|risulta\s+|"
    r"risultano\s+|appare\s+|appaiono\s+)?(?:sufficient\w+|insufficient\w+|efficac\w+|inefficac\w+|convincent\w+|"
    r"complet\w+\s+e\s+corrett\w+)\b",
    r"\bobiettiv\w+\s+(?:\w+\s+){0,4}?(?:è|risulta|appare)\s+(?:non\s+)?(?:pertinent|rilevant|irrilevant)\w*",
]
EXTRA_MERIT = DNSH_CONCLUSION + vc.LEGAL_READING + vc.PROMISE


def lenient(path):
    """Valori dei fatti ed evidenze come indicate nel testo o dall'utente."""
    return vc.is_value_path(path) or path.endswith("/evidenze_indicate")


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, lenient=lenient)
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

    open_r, targets, regole = vc.check_register(
        doc["regole"], errs, label="regola", keys=RULE_KEYS, by_id=by_id, docs=docs, enums={"tema": TEMI},
        allowed=RULE_STATUSES, read_only=True)

    # Registro dei sei obiettivi: una voce per obiettivo; MANCANTE solo per un obiettivo senza dichiarazione né testo.
    open_o, t_o, _ = vc.check_register(
        doc["obiettivi"], errs, label="obiettivo", keys=OBJ_KEYS, by_id=by_id, docs=docs,
        enums={"obiettivo": set(OBIETTIVI)}, optional_text=("evidenze_indicate",), as_written=("evidenze_indicate",),
        null_when_unresolved=("evidenze_indicate",), allowed=vc.ITEM_STATUSES)
    targets.update(t_o)
    seen = []
    for i, o in enumerate(doc["obiettivi"], 1):
        if not isinstance(o, dict):
            continue
        lab = f"obiettivo {i}"
        if o.get("obiettivo") in seen:
            errs.append(f"{lab}: obiettivo '{o.get('obiettivo')}' già registrato (una voce per obiettivo)")
        seen.append(o.get("obiettivo"))
        vc.check_ids(o.get("regole_ids"), regole, lab, errs, "regole_ids")
        if o.get("status") == "MANCANTE" and (o.get("evidenze_indicate") is not None or o.get("regole_ids")
                                              or o.get("documenti_ids") or o.get("fonti_ids")):
            errs.append(f"{lab}: MANCANTE: nessuna dichiarazione né testo letto, quindi evidenze, regole, fonti e "
                        "documenti vuoti (si chiede il dato con una domanda)")

    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("obiettivi",))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    if PRIMARY in vc.examined_categories(by_id) and not doc["regole"]:
        errs.append("regole: la call o l'avviso è incollato ed esaminato: la scheda riporta almeno una regola DNSH letta "
                    "(o dichiara NON_APPLICABILE la fonte che non ne contiene)")
    blocked = vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id,
                               registers=("regole", "obiettivi"), open_items=open_r or open_o,
                               open_reason="regole da confermare o in conflitto, obiettivi dichiarati, mancanti o non "
                                           "letti in un testo fornito",
                               primary=PRIMARY)
    if not blocked:
        missing = [o for o in OBIETTIVI if o not in seen]
        if missing:
            errs.append("obiettivi: la scheda operativa registra tutti e sei gli obiettivi ambientali, uno per voce "
                        "(MANCANTE se l'utente non dichiara nulla e nessun testo ne parla); mancano: " + ", ".join(missing))
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_dnsh_checker.py", validate))
