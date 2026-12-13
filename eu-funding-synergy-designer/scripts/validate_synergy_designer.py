#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-synergy-designer (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_synergy_designer.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(progetto, beneficiario), le regole su doppio finanziamento, cumulo, cofinanziamento e sinergie SOLO lette nei testi
incollati ed esaminati (Grant Agreement, atto dell'altro finanziamento, linee guida del programma), il registro degli
altri finanziamenti e progetti e quello delle voci di costo con importo e periodo come dichiarati o letti (in una voce
letta i numeri compaiono nel testo letto), il collegamento neutro fra una voce di costo e i finanziamenti a cui l'utente
o il testo la attribuisce, le operazioni aritmetiche SOLO su valori dichiarati o letti dello stesso registro, ricalcolate
e mostrate come tali, documenti, fonti da consultare per categoria, domande, rinvii e rifiuti, l'esito determinato dalle
regole e, in modo euristico, l'assenza di conclusioni sul doppio finanziamento o sul cumulo, di combinazioni raccomandate
e di costi dichiarati ammissibili. NON valuta le sovrapposizioni e NON verifica che i testi dicano quanto riportato.
"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-synergy-designer"
FATTI = ("progetto", "beneficiario")
ESSENZIALI = ("progetto", "beneficiario")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
TEMI = {"doppio_finanziamento", "cumulo", "cofinanziamento", "sinergie_e_trasferimenti",
        "tracciabilita_e_documentazione", "altro"}
UNITA = {"euro", "altro"}
RULE_STATUSES = {"VERIFICATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "NON_APPLICABILE"}
DOC_CATEGORIE = {"atto_di_concessione", "budget_o_piano_finanziario", "fattura_o_giustificativo", "documento_interno",
                 "altro"}
FONTI = {"grant_agreement", "atto_altro_finanziamento", "linee_guida_programma"}
PRIMARY = "grant_agreement"
LISTS = ("regole", "finanziamenti", "voci_di_costo", "aritmetica", "documenti", "fonti_da_consultare", "questions",
         "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
RULE_KEYS = {"id", "tema", "descrizione", "testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
AS_WRITTEN = ("periodo", "importo")
VALUE_KEYS = {"id", "descrizione", "periodo", "importo", "numero", "unita", "testo_letto", "riferimento_fonte",
              "fonti_ids", "documenti_ids"} | vc.META
FIN_KEYS = VALUE_KEYS | {"programma_o_ente"}
COST_KEYS = VALUE_KEYS | {"finanziamenti_ids"}
EXTRA_KEY_PARTS = ("doppio_finanziamento_", "sovrapposizion", "cumulabil", "compatibil", "combinazion", "rischio",
                   "esito", "allocazione_consigliata")
# Nessuna conclusione sul doppio finanziamento o sul cumulo, nessuna combinazione raccomandata (la descrizione neutra di
# una regola letta, «divieto di dichiarare due volte lo stesso costo», non è una conclusione).
SYNERGY_CONCLUSION = [
    r"\b(?:non\s+c'è|nessun\w*|assenza\s+di|senza|esclus\w+\s+(?:il|ogni))\s+(?:rischio\s+di\s+)?doppi\w+\s+finanziament\w+",
    r"\bdoppi\w+\s+finanziament\w+\s+(?:è\s+|risulta\s+)?(?:esclus\w+|evitat\w+|assent\w+|present\w+|accertat\w+|"
    r"scongiurat\w+|improbabil\w+|probabil\w+)",
    r"\b(?:nessuna|non\s+c'è|senza)\s+(?:sovrapposizion\w+|duplicazion\w+)|\b(?:sovrapposizion\w+|duplicazion\w+)\s+"
    r"(?:è\s+|risulta\s+)?(?:esclus|assent|present|accertat|evitat)\w*",
    r"\bcumul\w+\s+(?:\w+\s+){0,2}?(?:è\s+|risulta\s+|sarebbe\s+)?(?:non\s+)?(?:consentit|ammess|vietat|possibil|esclus|"
    r"permess|compatibil)\w*",
    r"\b(?:combinazion\w+|sinergi\w+|abbinament\w+)\s+(?:\w+\s+)?(?:consigliat\w+|raccomandat\w+|ottimal\w+|miglior\w+|"
    r"ideal\w+|vincent\w+|possibil\w+|ammess\w+|consentit\w+)",
    r"\b(?:potete|puoi|si\s+può|potrete|possiamo|non\s+potete)\s+(?:\w+\s+)?(?:combinare|abbinare|cumulare|imputare|"
    r"rendicontare|finanziare|coprire)\b",
    r"\b(?:è|sono|risulta|risultano)\s+(?:pienamente\s+)?(?:non\s+)?(?:complementar|compatibil|cumulabil|sovrapponibil)\w*",
    r"\b(?:finanziat\w+|imputat\w+|rendicontat\w+|dichiarat\w+|pagat\w+)\s+due\s+volte\b",
]
EXTRA_MERIT = SYNERGY_CONCLUSION + vc.COST_DECIDED + vc.LEGAL_READING + vc.PROMISE


def lenient(path):
    """Valori dei fatti; periodo, importo, unità ed ente come dichiarati o letti."""
    return vc.is_value_path(path) or path.endswith(("/importo", "/unita", "/periodo", "/programma_o_ente"))


def check_values(items, label, keys, errs, by_id, docs, extra_text=()):
    """Registro con periodo e importo come scritti (finanziamenti, voci di costo)."""
    res = vc.check_register(items, errs, label=label, keys=keys, by_id=by_id, docs=docs,
                            optional_text=AS_WRITTEN + tuple(extra_text), as_written=AS_WRITTEN,
                            null_when_unresolved=AS_WRITTEN + ("numero", "unita"))
    for i, v in enumerate(items, 1):
        if not isinstance(v, dict):
            continue
        lab = f"{label} {i}"
        if v.get("importo") is None and (v.get("numero") is not None or v.get("unita") is not None):
            errs.append(f"{lab}: importo null: numero e unita null")
        if v.get("importo") is not None and v.get("unita") not in UNITA:
            errs.append(f"{lab}: unita '{v.get('unita')}' non ammessa (ammesse: {', '.join(sorted(UNITA))})")
        vc.check_number_as_written(v, lab, errs, text_field="importo")
    return res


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

    open_r, targets, _ = vc.check_register(
        doc["regole"], errs, label="regola", keys=RULE_KEYS, by_id=by_id, docs=docs, enums={"tema": TEMI},
        allowed=RULE_STATUSES, read_only=True)
    open_f, t_f, fin = check_values(doc["finanziamenti"], "finanziamento", FIN_KEYS, errs, by_id, docs,
                                    extra_text=("programma_o_ente",))
    open_c, t_c, voci = check_values(doc["voci_di_costo"], "voce di costo", COST_KEYS, errs, by_id, docs)
    targets.update(t_f)
    targets.update(t_c)
    for i, v in enumerate(doc["voci_di_costo"], 1):
        if isinstance(v, dict):
            vc.check_ids(v.get("finanziamenti_ids"), fin, f"voce di costo {i}", errs, "finanziamenti_ids")
    dup = set(fin) & set(voci)
    if dup:
        errs.append("id ripetuti fra finanziamenti e voci di costo: " + ", ".join(sorted(dup)))
    # Aritmetica solo dentro lo stesso registro (importi di finanziamenti con importi di finanziamenti, voci con voci).
    valori = {k: dict(v, _registro="finanziamenti") for k, v in fin.items()}
    valori.update({k: dict(v, _registro="voci_di_costo") for k, v in voci.items()})
    vc.check_aritmetica_dichiarata(doc["aritmetica"], valori, errs, homogeneous="_registro")

    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc,
                       sections=("finanziamenti", "voci_di_costo"))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    if PRIMARY in vc.examined_categories(by_id) and not doc["regole"]:
        errs.append("regole: il Grant Agreement è incollato ed esaminato: la scheda riporta almeno una regola letta su "
                    "doppio finanziamento, cumulo o cofinanziamento (o dichiara NON_APPLICABILE la fonte che non ne "
                    "contiene)")
    extra = [] if doc["finanziamenti"] else ["nessun finanziamento o progetto registrato"]
    blocked = vc.outcome_rules(doc, errs, facts_status=st, essentials=ESSENZIALI, fonti=FONTI, by_id=by_id,
                               registers=("regole", "finanziamenti", "voci_di_costo"),
                               open_items=open_r or open_f or open_c,
                               open_reason="regole da confermare o in conflitto, finanziamenti o voci di costo dichiarati "
                                           "e non letti in un testo fornito",
                               primary=PRIMARY, extra_blockers=extra)
    if blocked and doc["aritmetica"]:
        errs.append("aritmetica: nessuna operazione in una scheda bloccata")
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_synergy_designer.py", validate))
