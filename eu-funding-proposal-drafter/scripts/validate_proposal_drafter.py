#!/usr/bin/env python3
"""Validatore della scheda di lavoro di eu-funding-proposal-drafter (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_proposal_drafter.py scheda.json

Controlla struttura, stati del vocabolario skills-core 0.4.0, coerenza fra stato ed evidenza, i dati essenziali
(opportunità, sezioni da redigere, organizzazione), i fatti su cui si costruisce la bozza SOLO come dichiarati
dall'utente o letti in un testo incollato (numeri come detti o scritti), le bozze per sezione con la marcatura fissa di
bozza da rivedere e la sezione come letta nel modello della proposta o indicata dall'utente, ogni frase collegata ad
almeno un fatto noto, i numeri di ogni frase presenti nei fatti collegati, impegni ed effetti futuri solo se un fatto
collegato li dichiara, documenti, fonti da consultare per categoria, domande, rinvii e rifiuti, l'esito determinato dalle
regole e, in modo euristico, l'assenza di promesse di esito, giudizi di qualità, conclusioni sulla prontezza e invii.
NON valuta il testo e NON verifica che i fatti siano veri né che la frase dica solo ciò che i fatti dicono.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "eu-funding-proposal-drafter"
FATTI = ("opportunita", "sezioni", "organizzazione")
ESSENZIALI = ("opportunita", "sezioni", "organizzazione")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
MARCATURA = "BOZZA DA RIVEDERE: testo di lavoro, non approvato e non presentato"
DOC_CATEGORIE = {"bozza_o_scheda_di_progetto", "studio_o_dati", "documento_interno", "altro"}
FONTI = {"call_o_topic", "modello_della_proposta"}
LISTS = ("fatti", "bozze", "documenti", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")
TOP_KEYS = {"scheda_version", "request_summary", "outcome", "outcome_reason"} | set(FATTI) | set(LISTS)
FATTO_KEYS = {"id", "contenuto", "testo_letto", "riferimento_fonte", "fonti_ids", "documenti_ids"} | vc.META
BOZZA_KEYS = {"id", "sezione", "riferimento_fonte", "versione", "marcatura", "frasi", "fonti_ids", "documenti_ids"} | vc.META
FRASE_KEYS = {"id", "testo", "fatti_ids"}
BOZZA_STATUSES = {"VERIFICATO", "DICHIARATO", "DA_CONFERMARE"}
LINKABLE_FACTS = ("opportunita", "organizzazione")  # fatti di primo livello a cui una frase può rinviare (per nome)
COMMITMENT_RE = re.compile(r"\bimpegn\w*|\bsi\s+obblig\w+|\bassum\w+\s+(?:l'|gli\s+)?obblig\w+|\bgarantir\w*\b|\bassicur\w+",
                           re.I)
EFFECT_RES = [re.compile(rx, re.I) for rx in vc.CAUSAL_CLAIM + vc.EFFECT_PRESENT]  # anche al presente (Tema 6)
SENT_RE = [r"\b(?:ho|abbiamo|è\s+stat[ao]|sono\s+stat[ie]|viene|verrà)\s+(?:già\s+)?(?:inviat\w+|trasmess\w+|presentat\w+|"
           r"caricat\w+|protocollat\w+)\b"]
EXTRA_KEY_PARTS = ("qualita", "punteggio_previsto", "valutazione_bozza", "invio", "pront")
EXTRA_MERIT = vc.PROMISE + vc.OUTCOME_FORECAST + vc.READINESS_CLAIM + vc.QUALITY_JUDGEMENT + SENT_RE
FREE_RE = re.compile(r"^/(?:fatti\[\d+\]/contenuto|bozze\[\d+\]/frasi\[\d+\]/testo)$")


def lenient(path):
    """Valori dei fatti di primo livello, contenuto dei fatti e frasi della bozza come dichiarati o letti (anche numeri)."""
    return vc.is_value_path(path) or FREE_RE.match(path) is not None


def effect(text):
    return any(rx.search(text) for rx in EFFECT_RES)


def check_bozze(doc, linkable, by_id, docs, errs):
    """Bozze per sezione: marcatura fissa, sezione letta o indicata, frasi collegate a fatti noti. Restituisce True se
    una sezione resta da confermare."""
    aperte = False
    for i, b in enumerate(doc["bozze"], 1):
        lab = f"bozza {i}"
        if not vc.keys_exact(b, BOZZA_KEYS, lab, errs):
            continue
        if vc.is_placeholder(b.get("sezione")):
            errs.append(f"{lab}: sezione reale richiesta (titolo come letto nel modello della proposta o indicato "
                        "dall'utente)")
        if vc.is_placeholder(b.get("versione")):
            errs.append(f"{lab}: versione reale richiesta (per esempio «1»)")
        if b.get("marcatura") != MARCATURA:
            errs.append(f"{lab}: marcatura obbligatoria e fissa: «{MARCATURA}»")
        vc.opt_text(b.get("riferimento_fonte"), f"{lab}: riferimento_fonte", errs)
        vc.check_meta(b, lab, errs, BOZZA_STATUSES, True, value_needs_value=False)
        vc.check_fonti_ids(b.get("fonti_ids"), by_id, lab, errs, required=False)
        vc.check_documenti_ids(b.get("documenti_ids"), docs, lab, errs)
        vc.check_examined_basis(b, by_id, docs, lab, errs)
        if b.get("status") == "VERIFICATO":
            if vc.is_placeholder(b.get("riferimento_fonte")):
                errs.append(f"{lab}: sezione VERIFICATO richiede riferimento_fonte (punto del modello o della call)")
            if not any(by_id.get(x, {}).get("examined") is True for x in b.get("fonti_ids") or [] if isinstance(x, str)):
                errs.append(f"{lab}: una sezione VERIFICATO si legge nel modello della proposta o nella call incollati "
                            "(fonti_ids con una fonte esaminata)")
        if b.get("examined") is not True and b.get("riferimento_fonte") is not None:
            errs.append(f"{lab}: riferimento_fonte solo per una sezione letta in un testo incollato ed esaminato")
        if b.get("status") not in vc.KNOWN:
            aperte = True
        frasi = b.get("frasi")
        if not isinstance(frasi, list) or not frasi:
            errs.append(f"{lab}: frasi: almeno una frase (una bozza senza fatti dichiarati o letti non si scrive)")
            continue
        seen = set()
        for j, fr in enumerate(frasi, 1):
            fl = f"{lab}, frase {j}"
            if not vc.keys_exact(fr, FRASE_KEYS, fl, errs):
                continue
            if vc.is_placeholder(fr.get("id")) or fr.get("id") in seen:
                errs.append(f"{fl}: id reale e univoco nella bozza richiesto")
            seen.add(fr.get("id"))
            testo = fr.get("testo")
            if vc.is_placeholder(testo):
                errs.append(f"{fl}: testo reale richiesto")
                continue
            ids = vc.check_ids(fr.get("fatti_ids"), linkable, fl, errs, "fatti_ids", required=True)
            for x in ids:
                if linkable[x].get("status") not in vc.KNOWN:
                    errs.append(f"{fl}: il fatto '{x}' è {linkable[x].get('status')}: una frase si regge solo su fatti "
                                "DICHIARATO o VERIFICATO (il dato aperto resta in fatti, non entra nel testo)")
            sources = [linkable[x].get("contenuto") for x in ids]
            extra = vc.unbacked_as_written(testo, sources)
            if extra:
                errs.append(f"{fl}: numeri non presenti nei fatti collegati ({', '.join(extra)}): nessun dato, cifra o data "
                            "inventati nella bozza")
            if COMMITMENT_RE.search(testo) and not any(isinstance(s, str) and COMMITMENT_RE.search(s) for s in sources):
                errs.append(f"{fl}: impegno, obbligo o garanzia nel testo senza un fatto collegato che lo dichiari: nessun "
                            "impegno inventato")
            if effect(testo) and not any(isinstance(s, str) and effect(s) for s in sources):
                errs.append(f"{fl}: effetto futuro o presente o nesso dato per dimostrato («porterà», «ridurrà», «dimezza», "
                            "«dimostra che») senza un fatto collegato che lo dichiari: la bozza descrive ciò che il "
                            "progetto prevede o mira a fare")
    vc.unique_ids(doc["bozze"], "bozze", errs)
    return aperte


def validate(doc, skills=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    errs = vc.check_forbidden(doc, extra_key_parts=EXTRA_KEY_PARTS, extra_merit=EXTRA_MERIT, lenient=lenient,
                              extra_text_checks=[vc.check_person_titles])
    if not vc.check_header(doc, TOP_KEYS, LISTS, errs):
        return errs
    allowed_rinvii = (vc.EU_SKILLS if skills is None else set(skills)) - {SELF}
    for k in FATTI:
        if not vc.check_fact(doc[k], k, errs, identity=(k == "opportunita")):
            return errs
    st = {k: doc[k].get("status") for k in FATTI}
    by_id = vc.check_fonti_da_consultare(doc["fonti_da_consultare"], FONTI, errs)
    vc.check_documenti(doc["documenti"], DOC_CATEGORIE, errs)
    docs = vc.doc_index(doc["documenti"])

    # Fatti: dichiarati dall'utente o letti in un testo incollato; mai aperti dalla skill (nessun fatto MANCANTE).
    open_f, targets, fatti = vc.check_register(
        doc["fatti"], errs, label="fatto", keys=FATTO_KEYS, by_id=by_id, docs=docs, required_text=("contenuto",),
        as_written=("contenuto",), as_said=("contenuto",), null_when_unresolved=("contenuto",),
        closed=("VERIFICATO", "DICHIARATO", "NON_APPLICABILE"), conflict_form=True)
    for x in fatti:
        if x in FATTI:
            errs.append(f"fatti: id '{x}' riservato ai fatti di primo livello")
    linkable = {k: v for k, v in fatti.items()}
    for k in LINKABLE_FACTS:
        linkable[k] = {"status": doc[k].get("status"), "contenuto": doc[k].get("value")}
    bozze_aperte = check_bozze(doc, linkable, by_id, docs, errs)

    for b in doc["bozze"]:
        if isinstance(b, dict) and isinstance(b.get("id"), str):
            targets.setdefault(b["id"], b.get("status"))
    targets.update(st)
    vc.register_targets(doc, targets)
    vc.check_questions(doc["questions"], targets, list(ESSENZIALI), errs, doc=doc, sections=("fatti",))
    vc.check_aux(doc, allowed_rinvii, SELF, errs, external=vc.EXTERNAL_REPOS)

    # Senza alcun fatto noto la bozza non si scrive: la scheda è bloccata come per un dato essenziale mancante.
    noti = any(f.get("status") in vc.KNOWN for f in fatti.values())
    st_esito = dict(st, fatti=("DICHIARATO" if noti else "MANCANTE"))
    extra = ["sezioni da confermare"] if bozze_aperte else []
    blocked = vc.outcome_rules(doc, errs, subject_scope=True,
                               facts_status=st_esito, essentials=ESSENZIALI + ("fatti",), fonti=FONTI,
                               by_id=by_id, registers=("fatti",), open_items=open_f,
                               open_reason="fatti da confermare, non verificabili o in conflitto", extra_blockers=extra)
    if blocked and doc["bozze"]:
        errs.append("bozze: nella scheda bloccata non si scrive alcuna bozza (mancano dati essenziali o fatti su cui "
                    "costruirla)")
    if not blocked and not doc["bozze"]:
        errs.append("bozze: la scheda operativa contiene almeno una bozza per una sezione richiesta")
    return errs


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_proposal_drafter.py", validate))
