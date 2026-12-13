#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-gender-equality (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_gender_equality.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto, organizzazione), i requisiti del piano per la parità di genere (GEP) SOLO letti nella call, nel work
programme o nelle linee guida incollati ed esaminati (pubblicazione, risorse, dati e monitoraggio, formazione), le
evidenze del GEP come dichiarate o lette nei documenti forniti (aperte finché il documento non è fornito), la dimensione
di genere del contenuto solo come dichiarata dall'utente o letta nella proposta incollata, documenti, fonti da consultare
per categoria, domande, rinvii e rifiuti, l'esito determinato dalle regole e, in modo euristico, l'assenza di conclusioni
sull'idoneità del GEP o sull'applicabilità del requisito, di giudizi sulla dimensione di genere e di statistiche su
persone (numeri o percentuali di donne, uomini, ricercatrici…). NON valuta il piano e NON verifica che i testi dicano
quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-gender-equality"
FATTI = ("progetto", "organizzazione")
ESSENZIALI = ("progetto", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
TEMI = {"pubblicazione", "risorse_dedicate", "dati_e_monitoraggio", "formazione", "ambito_e_soggetti", "altro"}
RULE_STATUSES = {"VERIFICATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "NON_APPLICABILE"}
DOC_CATEGORIE = {"gep_pubblicato", "atto_di_approvazione", "piano_di_formazione", "documento_interno", "altro"}
FONTI = {"call_o_avviso", "linee_guida_gep", "proposta"}
PRIMARY = "call_o_avviso"
LISTS = ("requisiti_gep", "evidenze_gep", "dimensione_di_genere", "documenti", "fonti_da_consultare", "questions",
         "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
REQ_KEYS = {"id", "tema", "descrizione", "testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
EV_KEYS = {"id", "requisiti_ids", "descrizione", "testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
DIM_KEYS = {"id", "descrizione", "wp", "testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
EXTRA_KEY_PARTS = ("statistic", "sesso", "donne", "uomini", "composizion", "valido", "validita", "rilevanz",
                   "esito_gep", "applicabilita")
# Nessuna conclusione sull'idoneità del GEP né sull'applicabilità del requisito all'ente, nessun giudizio sulla
# dimensione di genere (la descrizione neutra di un requisito letto non è una conclusione).
GENDER_CONCLUSION = [
    r"\b(?:gep|piano\s+per\s+(?:la\s+)?(?:parità|uguaglianza)\s+di\s+genere)\s+(?:\w+\s+)?(?:è\s+|risulta\s+|appare\s+|"
    r"sarebbe\s+)?(?:non\s+)?(?:valid\w+|idone\w+|conform\w+|complet\w+|sufficient\w+|accettabil\w+|in\s+regola|ok)\b",
    r"\brequisit\w+\s+(?:del\s+|sul\s+)?gep\s+(?:è\s+|risulta\s+)?(?:non\s+)?(?:soddisfatt|rispettat|assolt|superat)\w*",
    r"\b(?:soddisfa|soddisfano|rispetta|rispettano|supera|superano)\s+(?:il\s+|i\s+|tutti\s+i\s+)?(?:requisit\w+\s+)?"
    r"(?:del\s+)?gep\b",
    r"\bdimension\w+\s+di\s+genere\s+(?:è\s+|risulta\s+|appare\s+|non\s+è\s+)?(?:non\s+)?(?:rilevant|irrilevant|"
    r"pertinent|adeguat|sufficient|assent|insufficient)\w*",
    r"\b(?:ente|organizzazion\w+|universit\w+|beneficiari\w+)\s+(?:\w+\s+)?(?:è\s+|risulta\s+|sono\s+)?(?:non\s+)?"
    r"(?:tenut\w+|obbligat\w+|esent\w+|esonerat\w+|soggett\w+)\s+(?:a|al|alla|dal|dalla|dall')\s*(?:gep|piano|requisit\w+)",
    r"\bgep\s+(?:non\s+)?(?:si\s+applica|è\s+applicabil\w+|serve|servirà|è\s+richiest\w+|è\s+necessari\w+)",
]
EXTRA_MERIT = GENDER_CONCLUSION + vc.LEGAL_READING + vc.PROMISE
# Nessuna statistica su persone: numeri o percentuali di donne, uomini, ricercatrici… (anche se l'utente li scrive).
PEOPLE = (r"donne|donna|uomini|uomo|ragazze|ragazzi|femmine|maschi|ricercatrici|ricercatori|docenti|dipendenti|"
          r"lavoratrici|lavoratori|studentesse|studenti|dottorande|dottorandi|persone|partecipanti|membri|personale")
PEOPLE_STATS_RE = re.compile(
    rf"\b\d[\d.,]*\s*(?:%|per\s*cento)?\s*(?:\w+\s+){{0,2}}?(?:{PEOPLE})\b|\b(?:{PEOPLE})\b\s*(?:\w+\s+){{0,3}}?"
    rf"(?:[:=]\s*|pari\s+a\s+|sono\s+)\d", re.I)
# Testo dei requisiti letto nella call o nelle linee guida (regole generali, non dati su persone) e punti del documento
# («sezione 3 sul personale»): esclusi.
READ_RULE_PATH_RE = re.compile(r"^/requisiti_gep\[\d+\]/(?:testo_letto|fonti\[\d+\]/riportato)$|/(?:source_ref|riferimento_fonte)$")


def lenient(path):
    """Valori dei fatti come dichiarati o letti."""
    return vc.is_value_path(path)


def people_stats(doc, errs):
    for path, s in vc.strings_path(doc):
        if READ_RULE_PATH_RE.search(path):
            continue
        if PEOPLE_STATS_RE.search(s):
            errs.append(f"statistica su persone (numeri o percentuali per sesso o ruolo) non ammessa nella scheda: si "
                        f"registra che il dato esiste nel documento, senza riportarlo: {path}: '{s[:60]}'")


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, lenient=lenient)
    people_stats(doc, errs)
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

    open_r, targets, requisiti = vc.check_register(
        doc["requisiti_gep"], errs, label="requisito", keys=REQ_KEYS, by_id=by_id, docs=docs, enums={"tema": TEMI},
        allowed=RULE_STATUSES, read_only=True)
    # Evidenze del GEP: aperte finché il documento non è fornito (VERIFICATO) o l'utente non le dichiara non applicabili.
    open_e, t_e, _ = vc.check_register(doc["evidenze_gep"], errs, label="evidenza", keys=EV_KEYS, by_id=by_id, docs=docs)
    # Dimensione di genere del contenuto: la dichiarazione dell'utente è la fonte della voce (DICHIARATO la chiude).
    open_g, t_g, _ = vc.check_register(doc["dimensione_di_genere"], errs, label="dimensione di genere", keys=DIM_KEYS,
                                       by_id=by_id, docs=docs, optional_text=("wp",),
                                       closed=("VERIFICATO", "DICHIARATO", "NON_APPLICABILE"))
    targets.update(t_e)
    targets.update(t_g)
    for i, e in enumerate(doc["evidenze_gep"], 1):
        if isinstance(e, dict):
            vc.check_ids(e.get("requisiti_ids"), requisiti, f"evidenza {i}", errs, "requisiti_ids")

    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc,
                       sections=("evidenze_gep", "dimensione_di_genere"))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    if PRIMARY in vc.examined_categories(by_id) and not doc["requisiti_gep"]:
        errs.append("requisiti_gep: la call è incollata ed esaminata: la scheda riporta almeno un requisito letto (o "
                    "dichiara NON_APPLICABILE la fonte che non ne contiene)")
    extra = [] if doc["evidenze_gep"] else ["nessuna evidenza del GEP dichiarata o letta"]
    vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id,
                     registers=("requisiti_gep", "evidenze_gep", "dimensione_di_genere"),
                     open_items=open_r or open_e or open_g,
                     open_reason="requisiti da confermare o in conflitto, evidenze dichiarate e non lette in un documento "
                                 "fornito, voci sulla dimensione di genere da confermare",
                     primary=PRIMARY, extra_blockers=extra)
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_gender_equality.py", validate))
