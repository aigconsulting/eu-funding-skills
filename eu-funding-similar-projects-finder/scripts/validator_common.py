#!/usr/bin/env python3
"""Regole comuni dei validatori delle schede di lavoro di eu-funding-skills (solo libreria standard).

Non è un comando: è importato dal validatore `validate_<nome>.py` di ciascuna skill pilotata. Sorgente unico:
`scripts/validator_common.py` alla radice del repo; ogni skill pilotata ne porta una COPIA identica nella propria cartella
`scripts/`, così il validatore funziona anche dalla sola cartella della skill installata (nessun import dalla radice né
fra skill). Le copie si allineano con `python3 scripts/sync_common.py` e si controllano con `--check`.

Adattato, per il contesto dei finanziamenti UE (call e topic, work programme, Grant Agreement e suoi allegati, Funding &
Tenders Portal, agenzie esecutive, autorità di gestione nei fondi a gestione concorrente), dalle regole comuni nate in
altri cataloghi dello stesso autore, copiando solo ciò che serve: nessun import fra repo.

Raccoglie: il vocabolario skills-core 0.4.0 (stati ed esiti); il rifiuto dei segnaposto (solo sul valore INTERO del
campo); la coerenza fra stato ed evidenza (VERIFICATO solo con fonte esaminata e datata, con la data del documento e non
del messaggio; DICHIARATO con nota; dichiarazione di un terzo riferita dall'utente, per esempio del Project Officer, mai
VERIFICATO; CONFLITTO_FONTI con almeno due fonti documentali distinte, esaminate e datate, e data_fonte null sulla voce;
documento esaminato senza data: al massimo DA_CONFERMARE); le fonti da consultare per categoria (una fonte scaricata,
consultata o citata ma non incollata resta PROPOSTA); i documenti citati (non forniti: mai VERIFICATO); le domande (al
massimo 3, prima i dati essenziali in ordine di priorità; `resolves` su un dato aperto, un documento citato e non fornito,
una fonte PROPOSTA, una sezione vuota o, chiedendone il documento, una voce DICHIARATO); la scheda bloccata (fonti
elencate per categoria, nessuna voce aperta dalla skill); rinvii solo testuali e per nome (EU_SKILLS, più il nome del repo
business-funding-skills), temi non coperti e rifiuti; il rifiuto di campi e formule di conclusione (ammissibilità,
conformità, convenienza, pareri, garanzie di esito, punteggi e probabilità, date e termini calcolati, importi, percentuali,
articoli, allegati e norme fuori dai campi di fonte o di valore) e di dati personali di persone fisiche; formule delle
fasi di gestione da aggiungere con `extra_merit` (ACTION_CLAIM, TIME_FORECAST, LEGAL_READING, SPEND_DECIDED,
COST_DECIDED, RISK_ESTIMATE, PROMISE); voci lette con parole e punto (`check_read_point`), valori come scritti
(`check_as_written`), registri generici (`check_register`) e aritmetica sui soli valori dichiarati o letti, ricalcolata
e mostrata come tale (`check_aritmetica_dichiarata`); per le skill di progettazione, caselle PROPOSTA senza contenuto
(`check_proposta_slot`), numeri come detti nella citazione dell'utente (`check_as_said`), collegamenti fra voci
(`check_links`) e formule di giudizio di qualità e di nesso causale dato per dimostrato (QUALITY_JUDGEMENT, CAUSAL_CLAIM).
Per le skill che preparano, rivedono, controllano e seguono la proposta (lotto S2): formule di prontezza della proposta
(READINESS_CLAIM), formati e limiti a memoria (FORMAT_MEMORY), cronoprogramma derivato a ritroso (BACKWARD_SCHEDULE) e
previsioni sull'esito (OUTCOME_FORECAST); `citazione_proposta` è testo citato dalla bozza incollata.

Lezioni delle prove cieche già applicate: il NOME del tema rifiutato è ammesso nei motivi di `refused`/`not_covered` e in
`outcome_reason` (mai un valore né una formula con cui la skill promette, consiglia o giudica); titolo, intestazione o
frontespizio valgono come punto solo per il dato che identifica il documento o il progetto (IDENTITY_FACTS); articoli,
paragrafi e Annex solo nei campi di fonte, con un messaggio che dice dove spostarli; durate e importi ammessi dentro la
citazione «…» dell'utente nella nota DICHIARATO; verbi di perimetro nelle domande con «deve» e domande che chiedono il
documento di una voce DICHIARATO; voce NON_APPLICABILE per dichiarazione dell'utente letta nel testo (examined true, parole
e punto, dato null); data della nota DICHIARATO = data della conversazione.

NON valuta la correttezza giuridica o economica e NON verifica che le fonti esistano o dicano quanto riportato; i
controlli sulle formule sono euristici.
"""
import datetime, json, math, pathlib, re

STATUSES = {"VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI",
            "IPOTESI", "PROPOSTA", "DECISIONE_APPROVATA", "MANCANTE", "NON_APPLICABILE"}
OUTCOMES = {"COMPLETO", "PARZIALE", "BLOCCATO_DA_DATI", "BLOCCATO_DA_FONTI"}
OPEN = {"MANCANTE", "DA_CONFERMARE", "NON_VERIFICABILE"}
ASKABLE = OPEN | {"CONFLITTO_FONTI"}  # dati su cui ha senso una domanda all'utente
KNOWN = ("VERIFICATO", "DICHIARATO")
MAX_QUESTIONS = 3
# Stati ammessi per i fatti e le voci di lavoro (le schede non usano IPOTESI né DECISIONE_APPROVATA).
FACT_STATUSES = {"VERIFICATO", "DICHIARATO", "MANCANTE", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI"}
ITEM_STATUSES = FACT_STATUSES | {"NON_APPLICABILE"}
# Una voce di registro si apre perché letta o dichiarata: la skill non apre voci MANCANTE.
READ_ITEM_STATUSES = ITEM_STATUSES - {"MANCANTE"}

# Segnaposto: rifiutato il valore INTERO (senza spazi, punteggiatura, maiuscole).
PLACEHOLDERS = {"nd", "na", "nonindicato", "nonindicata", "nonindicati", "nonindicate", "nonspecificato",
                "nonspecificata", "ignoto", "ignota", "unknown", "tbd", "tba", "todo", "dadefinire",
                "dacompilare", "daverificare", "xxx", "loremipsum", "null", "none", "nessuno", "boh",
                "nonnoto", "nonnota", "sconosciuto", "sconosciuta", "vedisopra", "comesopra"}

META = {"status", "note", "examined", "source_ref", "data_fonte", "fonti"}
FACT_KEYS = META | {"value"}
FONTE_KEYS = {"source_ref", "examined", "data_fonte", "riportato"}
QUESTION_KEYS = {"id", "text", "resolves"}
# Parole di una fonte esaminata, citate come sono (anche «deve», importi, termini, etichette): esclusi dai filtri sulle
# formule; ammessi solo se la fonte è esaminata (lo controlla ciascun validatore o check_fonti_conflitto).
# `citazione_proposta` (lotto S2): parole della bozza della proposta incollata, citate dove si trova un elemento richiesto.
QUOTED_KEYS = {"riportato", "testo_letto", "citazione_proposta"}
# Testo LETTO da una fonte esaminata: qui sono ammessi riferimenti, articoli, termini, importi e date come compaiono.
SOURCE_TEXT_KEYS = {"source_ref", "riferimento_fonte"} | QUOTED_KEYS
# Fonti da consultare: categorie comuni alle skill (ciascuna ne sceglie un sottoinsieme).

FORBIDDEN_KEY_PARTS = ("ammissib", "ammess", "eleggib", "idone", "soddisf", "conform", "certific", "parere", "opinion",
                       "conclusion", "verdett", "giudizio", "qualific", "classific", "punteggio", "score", "rating", "ranking",
                       "probabil", "stima", "stimat", "prevision", "forecast", "convenien", "vantagg", "raccomand",
                       "consigli", "suggeri", "miglior", "preferit", "garanzia_esito", "esito_atteso", "esito_requisit",
                       "giorni_mancanti", "data_calcolata", "scadenza_calcolata", "termine_calcolato", "massimale",
                       "soglia", "de_minimis", "plafond", "residuo", "regime_applicabile", "regime_corretto",
                       "dimensione_impresa", "classe_dimensional", "inviat", "invio")
FORBIDDEN_KEYS_EXACT = {"sent", "esito_merito", "voto", "esito_ammissibilita", "pmi"}

# Formule generali: rifiutate ovunque, anche nelle domande e nei motivi di rifiuto (salvo i nomi dei temi, vedi sotto).
ASSERTIVE = [
    # conformità, regola, adeguatezza
    r"\b(è|sei|siete|siamo|risulta|risultano|sono)\s+(non\s+)?(conform|in regola|a norma)",
    r"\b(è|sono|risulta|risultano|appare|appaiono|ritengo|riteniamo)\s+(non\s+)?(in)?(adeguat|sufficient|idone)\w*",
    # obblighi e consigli
    r"\b(avete|ha|hanno|hai)\s+l'obbligo\b|\b(siete|è|sono|sei)\s+(tenut\w+|obbligat\w+)\s+(a|di)\b",
    r"\b(dovete|dovrete|dovreste|deve|devono|bisogna|occorre|conviene|converrebbe|converrà)\b",
    r"\b(si consiglia|consigliamo|consiglierei|consigliat[oaie]|raccomandiamo|raccomando|si raccomanda|raccomandazion\w+|"
    r"raccomandabil\w+|suggeriamo|suggerisco|suggerirei|a mio avviso|a nostro avviso|ritengo|riteniamo)\b",
    r"\bconsiglio\b(?!\s+(?:di\s+amministrazione|direttivo|regionale|comunale|camerale|di\s+gestione|dei\s+ministri|"
    r"europeo|di\s+stato|di\s+sorveglianza))",
    # garanzie di esito (non lo strumento «garanzia», né «prestito garantito»)
    r"\b(?:vi|ti|le|gli|ci)\s+garantisc\w+|\bgarantiamo\b|\bvi\s+assicuriamo\b|\bassicuro\b|"
    r"\bgaranzia\s+(?:di|del|dell'|della|sul|sull'|sulla)\s*(?:esito|successo|ottenimento|approvazione|ammission\w+|"
    r"ammissibilità|vincita)",
    r"\b(?:sicuramente|certamente|di\s+sicuro|senz'altro)\s+(?:otterr\w+|ammess\w+|finanziat\w+|approvat\w+|vincer\w+|"
    r"accolt\w+)|\b(?:otterrete|otterrai|otterremo|sarete\s+finanziat\w+|sarete\s+ammess\w+|vincerete)\b",
    # punteggi e probabilità di esito
    r"\bpunteggi\w*\s+(?:di\s+|del\s+|della\s+)?(?:ammissibilità|merito|successo|rischio|complessiv\w+|final\w+|"
    r"stimat\w+|attes\w+|previst\w+|ottenibil\w+)",
    r"\bprobabilit\w+\s+(?:di\s+)?(?:successo|vincere|vittoria|ottenere|ottenimento|finanziamento|approvazione|"
    r"ammissione|esito)",
    r"\b(?:alta|media|bassa|elevata|buona|scarsa)\s+probabilit\w+|\b(?:chance|possibilità)\s+(?:alt\w+|buon\w+|"
    r"elevat\w+|bass\w+|scars\w+)",
    # date e termini calcolati o previsti dalla skill
    r"\b(?:mancan(?:o|a|ano)|rest(?:a|ano)|tra|fra)\s+(?:ancora\s+|solo\s+|soltanto\s+)?(?:\d+|un|uno|una|due|tre|quattro|cinque|sei|sette|otto|nove|dieci|quindici|"
    r"venti|trenta|qualche|pochi|poche)\s+(?:giorn\w*|settiman\w+|mes[ei]|ann[oi]|or[ae])\b",
    r"\b(?:scadrà|scadranno|chiuderà|chiuderanno|aprirà|apriranno|riaprirà|sarà\s+apert\w+|sarà\s+chius\w+|"
    r"resterà\s+apert\w+)\b",
    # tempi giudicati o date ricavate a ritroso dalla skill : «siete in tempo», «in tempo utile», «a ritroso»
    r"\b(?:siete|sei|siamo|è|sono|essere|restate|restiamo)\s+(?:ancora\s+|ampiamente\s+|abbondantemente\s+)?in\s+tempo\b|"
    r"\bin\s+tempo\s+utile\b|\bfuori\s+tempo\b|\ba\s+ritroso\b|\bc'è\s+(?:ancora\s+)?tempo\b|\bmargine\s+di\s+tempo\b",
]
# Importi, percentuali, rapporti: rifiutati fuori dai campi in cui si riportano valori dichiarati o letti (`lenient`).
AMOUNT = [r"€|\b(euro|eur)\b(?!-)|\d\s*%|\b\d+\s*/\s*(5|10|100)\b|\b\d+\s*punti\b"]
# Confronto fra strumenti o offerte («più conveniente») e ritorni economici («risparmio», «rendimento»): parte di MERIT.
MERIT_COMPARE = (r"\b(?:più|meno)\s+(?:convenient\w+|vantaggios\w+|economic\w+|oneros\w+|costos\w+|car[oaie]|adatt\w+|"
                 r"indicat\w+|interessant\w+|sostenibil\w+)")
MERIT_RETURNS = r"\b(?:risparmi\w+|guadagn\w+|rendiment\w+|ritorn\w+\s+(?:economic\w+|sull'investimento))\b"
# Formule di conclusione sul MERITO: rifiutate ovunque tranne le domande aperte e i motivi di rifiuto o non copertura.
MERIT = [
    # ammissibilità e requisiti
    r"\b(?:è|sei|siete|siamo|sono|risulta|risultano|sarebbe|sarebbero|sarete|sarà|appare|appaiono|resta|restano)\s+"
    r"(?:non\s+|probabilmente\s+|sicuramente\s+|certamente\s+)?(?:ammissibil\w*|ammess\w+|eleggibil\w*|finanziabil\w*|"
    r"beneficiari\w*|idone\w+)\b",
    r"\b(?:siete|sei|è|sono|siamo|risulta|risultano|sarebbe|sarebbero|sarete|sarà)\s+esclus\w+\s+(?:dal|dalla|dall'|dai|"
    r"dalle)\s*(?:bando|avviso|misura|contribut\w+|finanziament\w+|agevolazion\w+|benefici\w*|aiut\w+|graduatori\w+)",
    r"\bammissibilità\s+(?:confermat\w+|accertat\w+|esclus\w+|verificat\w+|positiv\w+|negativ\w+|garantit\w+|"
    r"probabil\w+|certa|sicura)",
    r"\b(?:possiede|possiedono|possedete|possiedi|possediamo|soddisfa|soddisfano|soddisfate|soddisfi|soddisfiamo|"
    r"rispetta|rispettano|rispettate|rispetti|rispettiamo|integra|integrano|supera|superano|superate)\s+"
    r"(?:già\s+|tutti\s+|pienamente\s+)?(?:il\s+|i\s+|tutti\s+i\s+|ogni\s+|l'\s*|la\s+|le\s+|un\s+|una\s+)?"
    r"(?:requisit\w+|criteri\w*|condizion\w+|soglia|soglie|parametr\w+)",
    r"\brequisit\w+\s+(?:è\s+|sono\s+|risulta\s+|risultano\s+|appare\s+)?(?:non\s+)?(?:soddisfatt\w+|rispettat\w+|"
    r"possedut\w+|integrat\w+|superat\w+|assolt\w+)",
    # dimensione d'impresa e soglie a memoria
    r"\b(?:è|siete|sei|siamo|sono|risulta|risultano|si\s+qualifica\w*\s+come|rientra\w*\s+(?:tra|fra|nella\s+"
    r"categoria\s+delle?))\s+(?:una\s+|un'\s*|delle\s+|le\s+)?(?:pmi|micro\s*impres\w+|piccol\w+\s+impres\w+|"
    r"medi\w+\s+impres\w+|grand\w+\s+impres\w+|start-?up\s+innovativ\w+)\b",
    r"\b(?:meno\s+di|inferior\w+\s+a|fino\s+a|non\s+superior\w+\s+a|oltre|sopra|sotto)\s+(?:i\s+|gli\s+|le\s+)?"
    r"\d[\d.,]*\s*(?:dipendent\w+|occupat\w+|ula|addett\w+|milion\w+|mln)\b",
    # regime di aiuto
    r"\b(?:massimal\w+|plafond|tetto|limite)\s+(?:de\s+minimis|di\s+aiuto|dell'aiuto)",
    r"\bde\s+minimis\b[^.;]{0,30}\b(?:residu\w+|disponibil\w+|capienz\w+|utilizzat\w+|superat\w+|rispettat\w+)|"
    r"\b(?:residu\w+|capienz\w+)\b[^.;]{0,30}\bde\s+minimis\b",
    r"\b(?:è|sono|costituisce|costituiscono|si\s+qualifica\w*|va\s+qualificat\w+|qualificabil\w+|rientra\w*|ricade\w*)\s+"
    r"(?:come\s+|nel\s+|nella\s+|nei\s+|tra\s+gli\s+|fra\s+gli\s+)?(?:un\s+|una\s+|il\s+)?(?:aiut\w+\s+di\s+stato|"
    r"regime\s+de\s+minimis|de\s+minimis|regim\w+\s+(?:di\s+)?(?:esenzion\w+|notificat\w+|quadro)|gber|"
    r"esenzion\w+\s+per\s+categori\w+)",
    r"\b(?:non\s+)?(?:è|sono|costituisce|costituiscono)\s+(?:un\s+)?aiut[oi]\b",
    # tipologia dello strumento decisa dalla skill
    r"\b(?:è|sono|risulta|risultano|si\s+qualifica\w*\s+come|va\s+qualificat\w+\s+come|va\s+classificat\w+\s+come|"
    r"si\s+classifica\w*\s+come|equivale\s+a|funziona\s+come|sarebbe|sarebbero)\s+(?:di\s+fatto\s+|sostanzialmente\s+)?"
    r"(?:un\s+|una\s+|un'\s*)?(?:contribut\w+|prestit\w+|finanziament\w+\s+agevolat\w+|garanzi\w+|equity|"
    r"investiment\w+\s+in\s+capitale|credit\w+\s+d'imposta|voucher|fondo\s+perduto|sovvenzion\w+)\b",
    # convenienza, scelta, previsioni
    MERIT_COMPARE,
    r"\b(?:convenienz\w+|convenient\w+|preferibil\w+|vantaggios\w+)\b",
    r"\b(?:miglior\w*|peggior\w*)\s+(?:opzion\w+|strument\w+|scelt\w+|offert\w+|soluzion\w+|misur\w+|bando|bandi|"
    r"alternativ\w+)|\bla\s+(?:scelta|soluzione|opzione)\s+(?:migliore|giusta|ideale|preferibile)",
    r"\b(?:scegliete|sceglierei|sceglieremmo|optate|opterei|puntate\s+su|punterei\s+su|andrei\s+su|"
    r"meglio\s+(?:il|la|lo|l'|un|una|puntare|scegliere|optare))\b",
    MERIT_RETURNS,
    r"\b(?:rata|rate|tan|taeg|van|tir|irr|npv|costo\s+effettivo|costo\s+totale)\s+(?:stimat\w+|calcolat\w+|"
    r"ricalcolat\w+|previst\w+|attes\w+)",
    r"\b(?:previsione|prevediamo|prevedo|si\s+prevede|stimiamo|stimo|stima\s+(?:del|della|dei|delle|di))\b",
    r"\b(?:intensità|aliquota|percentuale|tasso)\s+(?:applicabil\w+|spettant\w+|ottenibil\w+|riconoscibil\w+|"
    r"probabil\w+|attes\w+|stimat\w+)",
    # «contributo atteso dal topic» riporta le parole del topic (expected outcome), non un importo atteso (seconda prova
    # cieca, Tema 6): escluso se seguito da dal/dalla/nel… topic, call, avviso, work programme, programma o bando.
    r"\b(?:importo|contributo|agevolazione|finanziamento|credito)\s+(?:spettant\w+|ottenibil\w+|riconoscibil\w+|"
    r"attes\w+(?!\s+(?:dal|dalla|dall'|dai|dagli|nel|nella|nell'|nei|negli)\s*(?:topic|call|avviso|work\s+programme|"
    r"programm\w+|band\w+))|stimat\w+|probabil\w+|massimo\s+ottenibil\w+)",
]
# Promesse di esito e impegni in un testo redatto dalla skill : «il progetto sarà finanziato», «verrà approvato».
PROMISE = [
    r"\b(?:sarà|saranno|verrà|verranno|viene|vengono)\s+(?:sicuramente\s+|certamente\s+|senz'altro\s+)?(?:finanziat\w+|"
    r"approvat\w+|ammess\w+|accolt\w+|premiat\w+|selezionat\w+|vincitric\w+|vincent\w+)",
    r"\b(?:esito|successo|approvazione|finanziamento)\s+(?:garantit\w+|assicurat\w+|cert[oa]|sicur[oa])\b",
]
# Domande all'utente: «deve/devono» ammessi solo con un verbo che chiede il perimetro della scheda («Quale misura deve
# coprire la scheda?»), mai se la domanda nomina obblighi, requisiti posseduti, scadenze, invii o importi.
# lezione delle prove cieche: anche i verbi di perimetro usati nelle SKILL («Per quale raccolta deve preparare
# l'elenco la scheda?»): preparare, elencare, contenere, trattare, seguire, tracciare, redigere, registrare, raccogliere.
QUESTION_SCOPE_MODAL_RE = re.compile(r"\b(?:deve|devono)\s+(?:essere\s+)?(?:tenere|tenut[oaie]|coprire|riguardare|includere|comprendere|"
                                     r"considerare|esaminare|descrivere|confrontare|preparare|elencare|contenere|trattare|"
                                     r"seguire|tracciare|redigere|registrare|raccogliere|riferirsi|"
                                     r"valutat\w+|considerat\w+|inclus\w+|"
                                     r"esaminat\w+|descritt\w+|analizzat\w+|copert\w+|confrontat\w+|preparat\w+|"
                                     r"elencat\w+|trattat\w+|seguit\w+|tracciat\w+|redatt\w+|raccolt\w+|"
                                     r"registrat\w+\s+nella\s+scheda)\b", re.I)
QUESTION_DUTY_RE = re.compile(r"\b(notific\w+|comunic\w+|obblig\w+|dovut\w+|necessari\w+|sanzion\w+|tenut\w+\s+(?:a|ad|al|alla|ai|alle)|"
                              r"presentat\w+|inviat\w+|scadenz\w+|ammissibil\w+|ammess\w+|conformit\w+|importo)\b", re.I)
# Nei motivi e nei temi di `refused`/`not_covered` (e, per la stessa lezione delle prove cieche, in `outcome_reason`) il NOME del
# tema rifiutato è sempre ammesso, anche in un elenco («garanzia di esito», «punteggio previsto», «giudizi di convenienza
# né raccomandazioni», «scelta fra programmi e raccomandazione»): il nome si toglie dal testo prima dei controlli sulle
# formule. Restano rifiutati i VALORI («alta probabilità», «punteggio 80», «punteggio alto»: TOPIC_VALUE, controllati sul
# testo intero) e le formule con cui la skill stessa promette, consiglia o giudica («vi garantiamo», «sicuramente
# finanziato», «conviene», «ti consiglio»: verbi e avverbi, che il nome non copre).
# Nomi che valgono anche da soli (sostantivi, mai verbi: «ti consiglio» resta una formula).
_TOPIC_ALONE = (r"garanzi[ae]|raccomandazion[ei]|interpretazion[ei]|consigli[o]?|suggeriment[oi]|promess[ae]|semafor[oi]|red\s+flags?")
# Nomi che valgono con il loro complemento («previsione dei tempi», «giudizio di convenienza», «calcolo della scadenza»).
_TOPIC_HEAD = (r"punteggi[o]?|probabilit[àa]|prevision[ei]|stim[ae]|calcol[oi]|giudizi[o]?|valutazion[ei]|"
               r"qualificazion[ei]|interpretazion[ei]|conclusion[ei]|scelt[ae]|indicazion[ei]|verific[ah]e?|validit[àa]|"
               r"posizion[ei]|livell[oi]|garanzi[ae]|raccomandazion[ei]|consigli[o]?|promess[ae]|assicurazion[ei]|"
               r"certificazion[ei]|attestazion[ei]")
_TOPIC_PREP = (r"(?:di|del|della|dello|dei|degli|delle|dell'|d'|sul|sulla|sullo|sui|sugli|sulle|sull'|su|fra|tra|per|in|"
               r"nel|nella|nei|nelle|nell'|a|al|alla|ai|alle|all'|circa)")
_TOPIC_OBJ = r"(?:\s*(?:il|lo|la|i|gli|le|l'|un|uno|una|un')\s*)?(?![\d])[^\W\d_]+"
TOPIC_NAME_PHRASE_RE = re.compile(
    r"(?<!\bvi )(?<!\bti )(?<!\bci )(?<!\ble )(?<!\bgli )(?<!\blo )"
    r"\b(?:(?:calcol[oi]|ricostruzion[ei])\s+(?:[^\W\d_]+\s+){0,5}?a\s+ritroso"
    rf"|(?:{_TOPIC_HEAD})\s*{_TOPIC_PREP}\s*{_TOPIC_OBJ}"
    r"|punteggi[o]?\s+(?:previst\w+|attes\w+|stimat\w+|ottenibil\w+|ipotetic\w+)"
    r"|probabilit[àa]\s+(?:previst\w+|stimat\w+)"
    r"|(?:tasso\s+di\s+errore|error\s+rate)\s+(?:previst\w+|stimat\w+|attes\w+)"
    r"|(?:prodotto|moltiplicazion\w+)\s+(?:di|tra|fra|della|delle)\s+probabilit[àa]\s+e\s+impatto"
    rf"|(?:{_TOPIC_ALONE}))\b", re.I)
# Valori su un tema: rifiutati anche dove il nome è ammesso (controllati sul testo prima di togliere i nomi).
TOPIC_VALUE = [
    r"\b(?:tasso\s+di\s+errore|error\s+rate)\s+(?:\w+\s+){0,4}?(?:pari\s+a|del|di|intorno|circa|sotto|sopra|inferiore|superiore|alt[oi]|bass[oi])\b",
    r"\b(?:alta|media|bassa|elevata|buona|scarsa|discreta|ottima)\s+probabilit\w+",
    r"\bprobabilit\w+\s+(?:\w+\s+){0,3}?(?:alt[ao]|bass[ao]|elevat[ao]|buon[ao]|scars[ao]|pari\s+a|del\s+\d|di\s+\d)",
    r"\b(?:punteggi\w*|voti?)\s+(?:\w+\s+){0,3}?(?:pari\s+a\s+|di\s+|intorno\s+a\s+|circa\s+)?\d",
    r"\b(?:punteggi\w*|voti?)\s+(?:\w+\s+){0,2}?(?:alt[oi]|bass[oi]|elevat[oi]|buon[oi]|scars[oi]|massim[oi]|minim[oi]|pien[oi]|ottim[oi])\b",
    r"\brischi\w*\s+(?:\w+\s+){0,2}?(?:alt[oi]|bass[oi]|elevat[oi]|null[oi]|minim[oi]|moderat[oi]|limitat[oi]|"
    r"contenut[oi]|trascurabil[ei])\b",
    r"(?<!\bnon )\b(?:diamo|offriamo|forniamo|daremo|rilasciamo|assicuriamo)\s+(?:la\s+|una\s+|il\s+|un\s+)?"
    r"(?:garanzi\w+|raccomandazion\w+|consigli\w*|punteggi\w*)",
]


def strip_topic_names(s):
    """Toglie dal testo i NOMI dei temi rifiutati (non i valori né le formule con cui la skill promette o consiglia)."""
    return TOPIC_NAME_PHRASE_RE.sub(" ", s)


def topic_value_hit(s):
    return next((rx for rx in TOPIC_VALUE if re.search(rx, s, re.I)), None)


# Parole di giudizio: vietate nei testi della scheda, esclusi richiesta citata, motivi di rifiuto o di non copertura.
JUDGEMENT_WORDS = [r"\b(in)?adegua(t\w+|tezza)\b", r"\b(in)?idone\w+", r"\bconform\w+", r"\bcompliant\b",
                   r"\bin regola\b"]
# Motivi di rinvio: il NOME del tema («verifica della conformità: se ne occupa la skill…») è ammesso.
TOPIC_NAME_RE = re.compile(r"\b(?:valutazion\w+|verific\w+|giudizi\w+|analisi|tema|esame|domand\w+|richiest\w+)\s+"
                           r"(?:dell'|della|delle|sull'|sulla|sulle|di|d')\s*(?:in)?(?:adeguatezza|conformità|idoneità)\b",
                           re.I)
NORM_RE = re.compile(r"\b(art\.?\s*\d|artt\.?\s*\d|articol[oi]\s+\d|d\.?\s?lgs\b|decreto legislativo|"
                     r"legge\s+n\.?\s*\d|legge\s+regionale\s+n|l\.\s*n\.\s*\d|l\.\s*r\.\s*n|d\.\s?m\.\s|d\.?\s?p\.?\s?r\.\s|"
                     r"regolamento\s*\(?ue\)?\s*n?\.?\s*\d|direttiva\s*\(?ue\)?\s*\d|gber\b|"
                     r"considerando\s+\d|allegat[oi]\s+([ivx]+|\d+)\b|comma\s+\d|paragraf[oi]\s+\d|lettera\s+[a-z]\)|"
                     r"capo\s+[ivx]+\b|annex\s+(?:[ivx]+|\d+)\b|articles?\s+\d|section\s+\d|paragraphs?\s+\d|"
                     r"punt[oi]\s+\d+(?:\.\d+)+)", re.I)
TERM_RE = re.compile(r"\b\d+\s*(ore|ora|giorni|giorno|mesi|mese|settimane|settimana|anni|anno|h)\b", re.I)
PERSONAL_RE = [
    ("indirizzo email", re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")),
    ("numero di telefono", re.compile(r"(?<![\w.])(?:(?:\+|00)\d{1,3}[\s.-]?)?(?:3\d{2}[\s.-]?\d{6,7}|0\d{1,3}[\s.-]\d{5,8})(?![\w.])"
                                      r"|(?<![\w.])(?:\+|00)\d{1,3}[\s.-]?\d(?:[\s.-]?\d){7,}(?![\w.])")),
    ("codice fiscale", re.compile(r"\b[A-Z]{6}\d{2}[A-EHLMPRST]\d{2}[A-Z]\d{3}[A-Z]\b", re.I)),
]
# Intestazione, indice o sommario non bastano per VERIFICATO sul contenuto di un documento.
INDEX_ONLY_RE = re.compile(r"\b(solo|soltanto|esclusivamente|unicamente|limitat\w+\s+(a|all'|alla|al))\b[^.;:]{0,60}"
                           r"\b(intestazion\w*|indic[ei]|sommari\w*|frontespizio|copertina|titolo)\b", re.I)
INDEX_REF_RE = re.compile(r"\b(intestazion\w*|indic[ei]|sommari\w*|frontespizio)\b", re.I)
TEXT_POINT_RE = re.compile(r"\b(punt[oi]|sezion[ei]|clausol[ae]|paragraf[oi]|par\.|articol[oi]|art\.|pagin[ae]|pag\.|righ[ea]|"
                           r"colonn[ae]|capitol[oi]|allegat[oi])\s*\d|§\s*\d", re.I)
SKILL_NAME_RE = re.compile(r"\b(?:business|eu)-[a-z]+(?:-[a-z]+)*\b")
LINK_RE = re.compile(r"https?://|\]\(|\.md\b|\.\./|www\.", re.I)
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PARTIAL_RE = re.compile(r"^\d{4}(-\d{2})?$")

MESI = ("gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre",
        "novembre", "dicembre")
# Data citata in source_ref: del MESSAGGIO dell'utente (vietata come data_fonte) o del DOCUMENTO (ammessa).
# «inviata il», «ricevuta il», «scritta il» sono la data propria di un documento (per esempio la comunicazione dell'ente);
# marcano il messaggio solo se riferiti alla chat («scritto in chat il…»); «incollato il…» è sempre la data in cui
# l'utente incolla.
MESSAGE_MARK_RE = re.compile(r"\b(messagg\w+|chat|conversazion\w+|incollat\w+\s+(?:il|in data|oggi)\b|"
                             r"(?:inviat|scritt|ricevut)\w*\s+(?:in|nella|nel)\s+(?:chat|conversazione|messaggio))", re.I)
DOC_MARK_RE = re.compile(r"\b(stampat\w+|aggiornat\w+|datat\w+|redatt\w+|approvat\w+|emess\w+|generat\w+|depositat\w+|firmat\w+|"
                         r"inviat\w+|ricevut\w+|spedit\w+|protocollat\w+|scritt\w+|pubblicat\w+|"
                         r"versione|revisione|rev\.|edizione|del documento|dell'estratto)\b", re.I)


def date_forms(iso):
    d = parse_date(iso[:10]) if isinstance(iso, str) else None
    if d is None:
        return []
    return [d.isoformat(), f"{d.day:02d}/{d.month:02d}/{d.year}", f"{d.day}/{d.month}/{d.year}",
            f"{d.day} {MESI[d.month - 1]} {d.year}", f"{d.day:02d} {MESI[d.month - 1]} {d.year}"]


def message_date_as_source(source_ref, data_fonte):
    """True se `data_fonte` compare in `source_ref` SOLO come data del messaggio dell'utente (incollato, chat…).
    Una data introdotta da una marca del documento («versione del», «inviata il», «pubblicata il») o senza marca è ammessa;
    vale la marca più vicina nella stessa proposizione."""
    if not (isinstance(source_ref, str) and isinstance(data_fonte, str)):
        return False
    verdicts = []
    for form in date_forms(data_fonte):
        for m in re.finditer(re.escape(form), source_ref):
            clause = re.split(r"[;,()]", source_ref[:m.start()])[-1]
            msg = [x.end() for x in MESSAGE_MARK_RE.finditer(clause)]
            doc = [x.end() for x in DOC_MARK_RE.finditer(clause)]
            verdicts.append("msg" if msg and (not doc or msg[-1] > doc[-1]) else "doc")
    return bool(verdicts) and all(v == "msg" for v in verdicts)


# Dichiarazione di un terzo riferita dall'utente (non un documento esaminato): DICHIARATO con nota sulla provenienza.
THIRD_PARTY_RE = re.compile(r"\b(?:ci|mi|gli|le|vi)\s+(?:ha|hanno)\s+(?:detto|riferito|assicurato|confermato)\b|\bce\s+l'\s*ha(?:nno)?\s+dett\w+|\ba\s+voce\b|"
                            r"\b(?:al|per)\s+telefono\b|\btelefonat\w+|\boralmente\b|\briferit\w+\s+dall?'?\s*utente\b|"
                            r"\bsecondo\s+(?:il|la|lo|l')\s*(?:project\s+officer|po|consulente|auditor|revisore|agenzia|"
                            r"commissione|autorità\s+di\s+gestione|coordinatore)\b", re.I)
CONSULT_MARK_RE = re.compile(r"\b(consultat\w*|consultazion\w*)", re.I)


def consultation_date_in_ref(source_ref, data_fonte):
    """True se `data_fonte` compare in `source_ref` come data di CONSULTAZIONE («pagina consultata il …»): la marca più
    vicina che la precede, nella stessa proposizione, è «consultata/consultazione»."""
    if not (isinstance(source_ref, str) and isinstance(data_fonte, str)):
        return False
    for form in date_forms(data_fonte):
        for m in re.finditer(re.escape(form), source_ref):
            clause = re.split(r"[;,()]", source_ref[:m.start()])[-1]
            cons = [x.end() for x in CONSULT_MARK_RE.finditer(clause)]
            doc = [x.end() for x in DOC_MARK_RE.finditer(clause) if not CONSULT_MARK_RE.match(x.group(0))]
            if cons and (not doc or cons[-1] > doc[-1]):
                return True
    return False


def is_placeholder(v):
    if not isinstance(v, str):
        return True
    s = re.sub(r"[\W_]+", "", v.casefold())
    return (not s) or s in PLACEHOLDERS


def parse_date(v):
    if not isinstance(v, str) or not DATE_RE.match(v):
        return None
    try:
        return datetime.date.fromisoformat(v)
    except ValueError:
        return None


def source_date_kind(v):
    """'full' (AAAA-MM-GG), 'partial' (AAAA o AAAA-MM) oppure None se non valida."""
    if parse_date(v):
        return "full"
    if isinstance(v, str) and PARTIAL_RE.match(v):
        y, _, m = v.partition("-")
        if 1 <= int(m or 1) <= 12 and int(y) > 0:
            return "partial"
    return None


def norm_key(k):
    return re.sub(r"[^a-z0-9]+", "_", str(k).casefold()).strip("_")


def walk(node, path=""):
    if isinstance(node, dict):
        for k, v in node.items():
            yield path + "/" + str(k), k, v
            yield from walk(v, path + "/" + str(k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk(v, f"{path}[{i}]")


def strings_path(node, path=""):
    if isinstance(node, str):
        yield path, node
    elif isinstance(node, dict):
        for k, v in node.items():
            yield from strings_path(v, path + "/" + str(k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from strings_path(v, f"{path}[{i}]")


def _is_quoted(path):
    """Testi che CITANO la richiesta dell'utente o le parole di una fonte esaminata: esclusi dal controllo sulle formule."""
    return (path == "/request_summary" or re.fullmatch(r"/refused\[\d+\]/request", path) is not None
            or path.rsplit("/", 1)[-1] in QUOTED_KEYS)


def _is_refusal_text(path):
    return re.fullmatch(r"/(refused|not_covered)\[\d+\]/(reason|topic)", path) is not None


def _is_question(path):
    return re.fullmatch(r"/questions\[\d+\]/text", path) is not None


def _is_referral_reason(path):
    return re.fullmatch(r"/rinvii\[\d+\]/motivo", path) is not None


def _is_source_text(path):
    return path.rsplit("/", 1)[-1] in SOURCE_TEXT_KEYS


def is_value_path(path):
    """Il valore di un fatto (`.../value`): non null solo se DICHIARATO o VERIFICATO (check_meta). Vi si riportano le
    parole dell'utente o del testo letto, anche con importi e termini; le formule di conclusione restano rifiutate."""
    return path.endswith("/value")


# Citazione del messaggio nella nota di un dato DICHIARATO: tra virgolette caporali «…» e attribuita all'utente (fuori dalle
# virgolette la nota nomina l'utente o il suo messaggio). È testo dell'utente, non conclusione della skill: i filtri sulle
# formule di conclusione, sugli importi e sulle durate non la leggono (durate e importi come detti, Tema 6 della prima
# prova cieca); restano attivi fuori dalle virgolette, e norme e dati personali restano rifiutati anche dentro.
QUOTE_RE = re.compile(r"«[^«»]{1,400}»")
QUOTE_ATTRIBUTION_RE = re.compile(r"\b(utente|messagg\w+)\b", re.I)


def declared_note_paths(doc):
    """Percorsi delle note in cui è ammessa la citazione «…» del messaggio dell'utente: dati e voci DICHIARATO, voci e fonti
    NON_APPLICABILE per dichiarazione dell'utente e fonti PROPOSTA annunciate (Tema 10: «siamo beneficiario unico»)."""
    out = set()

    def rec(node, path):
        if isinstance(node, dict):
            if node.get("status") in ("DICHIARATO", "NON_APPLICABILE", "PROPOSTA") and isinstance(node.get("note"), str):
                out.add(path + "/note")
            for k, v in node.items():
                rec(v, path + "/" + str(k))
        elif isinstance(node, list):
            for i, v in enumerate(node):
                rec(v, f"{path}[{i}]")
    rec(doc, "")
    return out


def strip_user_quotes(s):
    """Toglie le citazioni «…» se la nota, fuori dalle virgolette, le attribuisce all'utente; altrimenti restituisce il testo."""
    rest = QUOTE_RE.sub(" ", s)
    return rest if rest != s and QUOTE_ATTRIBUTION_RE.search(rest) else s


OPEN_QUESTION_RE = re.compile(r"^\s*(chi|quale|quali|qual|come|dove|quando|che cosa|cosa|in quale|in quali|da chi|con quale|per quale|"
                              r"a quale|a chi|di quale|su quale)\b", re.I)


def check_forbidden(doc, extra_key_parts=(), extra_merit=(), extra_text_checks=(), lenient=is_value_path, merit=None,
                    allowed_keys=()):
    """Campi e formule di conclusione, parere, garanzia, punteggio, convenienza, data calcolata; importi, norme e termini
    fuori posto; dati personali.
    `lenient(path)`: campi in cui si riportano valori dichiarati o letti (importi, percentuali, termini, date come scritti):
    lì non valgono i controlli su importi, norme e termini, ma valgono quelli sulle formule di conclusione.
    `extra_text_checks`: funzioni (path, testo) -> messaggio|None, applicate ai testi non citati.
    `merit`: elenco di base delle formule sul merito (default MERIT).
    `allowed_keys`: nomi di campo esatti, propri della skill, esclusi dal controllo sui nomi (per esempio
    `probabilita_dichiarata`, che riporta solo il valore di scala dichiarato dall'utente)."""
    errs = []
    key_parts = FORBIDDEN_KEY_PARTS + tuple(extra_key_parts)
    for path, key, _ in walk(doc):
        n = norm_key(key)
        if key in allowed_keys:
            continue
        if n in FORBIDDEN_KEYS_EXACT or any(p in n for p in key_parts):
            errs.append(f"campo di conclusione, punteggio, stima o azione non ammesso: {path}")
    merit = list(MERIT if merit is None else merit) + list(extra_merit)
    quoted_notes = declared_note_paths(doc)
    for path, s in strings_path(doc):
        for what, rx in PERSONAL_RE:
            if rx.search(s):
                errs.append(f"dato personale di una persona fisica ({what}) non ammesso nel testo della scheda: {path}")
        if _is_quoted(path):
            continue
        refusal = _is_refusal_text(path)
        loose = lenient(path) if lenient else False
        s_formula = strip_user_quotes(s) if path in quoted_notes else s
        s_named = SKILL_NAME_RE.sub(" ", s_formula)  # il nome di una skill non è una formula
        names_ok = refusal or path == "/outcome_reason"
        s_assert = strip_topic_names(s_named) if names_ok else s_named
        if _is_question(path) and not QUESTION_DUTY_RE.search(s):
            s_assert = QUESTION_SCOPE_MODAL_RE.sub(" ", s_assert)
        # Nei motivi e nei temi di `refused`/`not_covered` si nomina la richiesta rifiutata («la skill non dice se siete
        # ammissibili»): valgono solo le formule generali, non quelle sul merito. Nelle domande aperte si chiede un dato.
        open_q = _is_question(path) and OPEN_QUESTION_RE.search(s)
        rules = ASSERTIVE if (open_q or refusal) else ASSERTIVE + merit
        if not loose:
            rules = rules + AMOUNT
        hit = topic_value_hit(s_named) if names_ok else None
        hit = hit or next((rx for rx in rules if re.search(rx, s_assert, re.I)), None)
        if hit is None and not refusal:
            if _is_referral_reason(path):
                s_words = TOPIC_NAME_RE.sub(" ", s_named)
            elif names_ok:  # il nome di un tema rifiutato non è un giudizio
                s_words = strip_topic_names(s_named)
            else:
                s_words = s_named
            hit = next((rx for rx in JUDGEMENT_WORDS if re.search(rx, s_words, re.I)), None)
        if hit:
            errs.append(f"formula di conclusione, parere, garanzia, punteggio, stima, data calcolata o importo "
                        f"non ammessa in {path}: '{s[:70]}'")
            continue
        if not _is_source_text(path) and not refusal and not loose:
            if NORM_RE.search(s):
                errs.append("norma, articolo, allegato o regolamento citato fuori da un campo di fonte (source_ref, "
                            "riferimento_fonte, riportato, testo_letto): il punto del documento incollato («articolo 1») va "
                            "in source_ref o riferimento_fonte; qui si scrive in modo neutro («letti nel regolamento "
                            f"incollato») in {path}: '{s[:60]}'")
            # lezione delle prove cieche: dentro una citazione «…» attribuita all'utente, nella nota di un dato DICHIARATO, le durate come dette
            # («per 72 mesi») sono ammesse, come già gli importi; fuori dalle virgolette il filtro resta.
            if TERM_RE.search(s_formula):
                errs.append(f"termine in ore, giorni, mesi o anni fuori da un campo di fonte in {path}: '{s[:60]}'")
        if not _is_source_text(path) and not refusal:
            for chk in extra_text_checks:
                msg = chk(path, s)
                if msg:
                    errs.append(msg)
    return errs


def keys_exact(obj, allowed, label, errs):
    if not isinstance(obj, dict):
        errs.append(f"{label}: atteso oggetto")
        return False
    extra, missing = sorted(set(obj) - allowed), sorted(allowed - set(obj))
    errs.extend(f"{label}: campo sconosciuto '{k}'" for k in extra)
    errs.extend(f"{label}: campo mancante '{k}' (usare null se il dato non c'è)" for k in missing)
    return not (extra or missing)


def opt_text(v, label, errs):
    if v is not None and is_placeholder(v):
        errs.append(f"{label}: usare null oppure un testo reale (segnaposto o vuoto rifiutato)")


def check_fonti_conflitto(fonti, label, errs):
    if not isinstance(fonti, list):
        errs.append(f"{label}: fonti deve essere un elenco")
        return
    refs = set()
    for i, f in enumerate(fonti, 1):
        if not keys_exact(f, FONTE_KEYS, f"{label}, fonte {i}", errs):
            continue
        if is_placeholder(f.get("source_ref")):
            errs.append(f"{label}, fonte {i}: source_ref reale richiesto")
        if f.get("examined") is not True:
            errs.append(f"{label}, fonte {i}: una fonte in conflitto deve essere esaminata (examined true)")
        if parse_date(f.get("data_fonte")) is None:
            errs.append(f"{label}, fonte {i}: data_fonte reale AAAA-MM-GG richiesta")
        if is_placeholder(f.get("riportato")):
            errs.append(f"{label}, fonte {i}: riportato (ciò che la fonte dice) reale richiesto")
        refs.add(f.get("source_ref"))
    if len(refs) < 2:
        errs.append(f"{label}: CONFLITTO_FONTI richiede almeno due fonti documentali distinte")


# Dati che IDENTIFICANO la misura o il documento (titolo letto): per questi il rimando a titolo, intestazione o frontespizio
# è ammesso in source_ref (lezione delle prove cieche); per condizioni e contenuti serve un punto del testo.
IDENTITY_FACTS = {"grant_agreement", "progetto", "controllo"}


def check_not_index_only(texts, label, errs, *, identity=False):
    """Intestazione, indice o sommario non bastano per VERIFICATO sul CONTENUTO di un documento. `identity`: il dato è il
    titolo che identifica la misura o il documento, che si legge proprio lì (nessun controllo)."""
    if identity:
        return
    for field, t in texts:
        if not isinstance(t, str):
            continue
        if INDEX_ONLY_RE.search(t):
            errs.append(f"{label}: {field} dichiara solo intestazione, indice o sommario: non basta per VERIFICATO sul contenuto "
                        "(usare DA_CONFERMARE con nota)")
        elif field == "source_ref" and INDEX_REF_RE.search(t) and not TEXT_POINT_RE.search(t):
            errs.append(f"{label}: source_ref rimanda a intestazione, indice o sommario senza un punto preciso del testo letto "
                        "(il rimando a titolo, intestazione o frontespizio vale solo per il dato che identifica la misura o il "
                        "documento; per condizioni e contenuti indicare il punto)")


def check_meta(o, label, errs, allowed, has_value, *, value_needs_value=True, identity=False):
    """Regole comuni stato/evidenza su un oggetto con le chiavi META."""
    st = o.get("status")
    if st not in STATUSES:
        errs.append(f"{label}: stato '{st}' fuori dal vocabolario skills-core 0.4.0")
        return
    if st not in allowed:
        errs.append(f"{label}: stato {st} non ammesso in questa sezione (ammessi: {', '.join(sorted(allowed))})")
    opt_text(o.get("note"), f"{label}: note", errs)
    ex = o.get("examined")
    if not isinstance(ex, bool):
        errs.append(f"{label}: examined deve essere true o false")
        ex = False
    opt_text(o.get("source_ref"), f"{label}: source_ref", errs)
    df = o.get("data_fonte")
    if df is not None:
        kind = source_date_kind(df)
        if kind is None:
            errs.append(f"{label}: data_fonte: usare null oppure una data reale (AAAA-MM-GG; AAAA o AAAA-MM solo con DA_CONFERMARE)")
        elif kind == "partial" and st != "DA_CONFERMARE":
            errs.append(f"{label}: data_fonte parziale ({df}): VERIFICATO richiede la data completa AAAA-MM-GG; "
                        "con data parziale lo stato massimo è DA_CONFERMARE con nota")
    if st == "CONFLITTO_FONTI":
        # Voce in conflitto: nessuna data propria; ciascun documento in conflitto porta la sua in fonti[].data_fonte.
        if df is not None:
            errs.append(f"{label}: CONFLITTO_FONTI ha data_fonte null: le date stanno nelle fonti in conflitto (fonti[].data_fonte), "
                        "ciascuna con la sua; la voce non sceglie una data")
    elif ex:
        # lezione delle prove cieche: una voce NON_APPLICABILE per dichiarazione dell'utente può essere stata letta nel testo incollato
        # (examined true, con parole e punto); lo stato lo dà la dichiarazione, il dato resta null.
        undated_ok = df is None and st in ("DA_CONFERMARE", "NON_VERIFICABILE", "NON_APPLICABILE")
        if o.get("source_ref") is None or (df is None and not undated_ok):
            errs.append(f"{label}: fonte esaminata richiede source_ref e data_fonte (un documento esaminato senza data ha data_fonte null "
                        "solo con DA_CONFERMARE o NON_VERIFICABILE e nota che lo dice: mai VERIFICATO)")
        if st not in ("VERIFICATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "NON_APPLICABILE"):
            errs.append(f"{label}: examined true ma stato {st}: una fonte esaminata dà VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, "
                        "CONFLITTO_FONTI o, se l'utente dichiara che la voce letta non lo riguarda, NON_APPLICABILE")
    elif df is not None:
        errs.append(f"{label}: data_fonte presente ma examined false (la data vale solo per una fonte esaminata)")
    if st == "VERIFICATO" and not ex:
        errs.append(f"{label}: VERIFICATO richiede una fonte esaminata (examined true, source_ref, data_fonte); "
                    "una dichiarazione in chat non è mai VERIFICATO")
    # Seconda prova cieca UE, Tema 8: in un controllo con riscontro `dichiarato` (submission-checker) la provenienza nella
    # nota riguarda il riscontro riferito, non la lettura del requisito: lo stato resta quello della lettura.
    third_on_check = o.get("riscontro") == "dichiarato"
    if st == "VERIFICATO" and not third_on_check and any(
            isinstance(o.get(k), str) and THIRD_PARTY_RE.search(o[k]) for k in ("note", "source_ref")):
        errs.append(f"{label}: dichiarazione di un terzo riferita dall'utente («ci ha detto», «a voce», «al telefono»): DICHIARATO con "
                    "nota sulla provenienza, mai VERIFICATO (serve il documento del terzo, incollato ed esaminato)")
    if st == "VERIFICATO":
        check_not_index_only([("note", o.get("note")), ("source_ref", o.get("source_ref"))], label, errs, identity=identity)
        if message_date_as_source(o.get("source_ref"), df):
            errs.append(f"{label}: data_fonte coincide con la data del messaggio citata in source_ref: data_fonte è la data del documento, "
                        "non quella in cui l'utente lo ha incollato")
    fonti = o.get("fonti", [])
    if st == "CONFLITTO_FONTI":
        check_fonti_conflitto(fonti, label, errs)
    elif fonti != []:
        errs.append(f"{label}: fonti ammesse solo con CONFLITTO_FONTI (altrimenti elenco vuoto)")
    if st == "DICHIARATO" and o.get("note") is None:
        errs.append(f"{label}: DICHIARATO richiede una nota che citi il messaggio dell'utente e la sua data (la data della "
                    "conversazione: i messaggi non ne hanno una propria)")
    if st in ("DA_CONFERMARE", "NON_VERIFICABILE", "NON_APPLICABILE", "CONFLITTO_FONTI") and o.get("note") is None:
        errs.append(f"{label}: {st} richiede una nota che ne spieghi il motivo")
    if st == "NON_APPLICABILE" and isinstance(o.get("note"), str) and not re.search(r"\b(messagg\w+|dichiar\w+)", o["note"], re.I):
        errs.append(f"{label}: NON_APPLICABILE solo per un'assenza dichiarata dall'utente: la nota cita il messaggio (la skill non lo deduce)")
    if value_needs_value:
        if st in KNOWN and not has_value:
            errs.append(f"{label}: {st} richiede il dato (null non è ammesso: usare MANCANTE)")
        if st in ("MANCANTE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "DA_CONFERMARE", "NON_APPLICABILE") and has_value:
            errs.append(f"{label}: {st} richiede dato null (il dato non si assegna per inferenza)")


def check_fact(o, label, errs, allowed=FACT_STATUSES, *, enum=None, boolean=False, identity=None):
    """Fatto con `value` e META. Restituisce True se la struttura è valida. `identity` (default: il fatto è in
    IDENTITY_FACTS): il dato identifica la misura o il documento, e il titolo letto basta come punto."""
    if not keys_exact(o, FACT_KEYS, label, errs):
        return False
    v = o.get("value")
    if v is not None:
        if boolean:
            if not isinstance(v, bool):
                errs.append(f"{label}: value deve essere true, false o null (come dichiarato; la skill non lo stabilisce)")
        elif enum is not None:
            if v not in enum:
                errs.append(f"{label}: value '{v}' non ammesso (ammessi: {', '.join(sorted(enum))} oppure null)")
        elif is_placeholder(v):
            errs.append(f"{label}: usare null oppure un testo reale (segnaposto o vuoto rifiutato)")
    check_meta(o, label, errs, allowed, v is not None, identity=(label in IDENTITY_FACTS) if identity is None else identity)
    return True


def unique_ids(items, label, errs):
    seen = set()
    for it in items:
        i = it.get("id") if isinstance(it, dict) else None
        if is_placeholder(i):
            errs.append(f"{label}: id reale richiesto")
        elif i in seen:
            errs.append(f"{label}: id '{i}' duplicato")
        seen.add(i)
    return seen


FONTE_ITEM_KEYS = {"id", "categoria", "descrizione", "testo_incollato", "riferimento_fonte"} | META
# Documento annunciato dall'utente («la scriveremo», «potrebbe arrivare», «te lo incollo dopo»): resta PROPOSTA.
FUTURE_DOC_RE = re.compile(
    r"\b(?:scriver(?:emo|ò|anno|à)|la scriviamo|lo scriviamo|arriver(?:à|anno)|potrebbe(?:ro)? arrivare|"
    r"incoller(?:ò|emo)|mander(?:ò|emo)|invier(?:ò|emo)|girer(?:ò|emo)|"
    r"(?:incoll|mand|gir|pass|invi)(?:o|iamo)\s+(?:dopo|più avanti|domani|appena|la prossima))", re.I)

# Dichiarazioni di terzi (Tema 7): la provenienza si nomina, il valore riferito non si riporta nel rifiuto.
THIRD_PARTY_RE = re.compile(r"\b(?:riferit[oaie]|secondo (?:il|la|lo|l'|i|le|gli)|ci ha detto|ci hanno detto|"
                            r"(?:il|la|lo|l')\s*\w+ (?:dice|sostiene|afferma) che|da un terzo|da terzi)", re.I)
THIRD_VALUE_TOPIC_RE = re.compile(r"margin|residu|punteggi|\bvot[oi]\b|\bscore|giudizi|valutazion|eccellen", re.I)
THIRD_VALUE_RE = re.compile(r"(?<![\w.,])\d+(?:[.,]\d+)*(?![\w])")

FONTE_ITEM_STATUSES = {"PROPOSTA", "VERIFICATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "NON_APPLICABILE"}


def check_fonti_da_consultare(items, categories, errs):
    """Fonti da consultare per CATEGORIA. Una fonte è esaminata solo se il suo testo è incollato nella conversazione:
    scaricata, consultata, «letta» o indicata (dall'utente o dall'agente) senza testo incollato resta PROPOSTA.
    Restituisce {id: voce}."""
    by_id = {}
    for i, f in enumerate(items, 1):
        lab = f"fonte {i}"
        if not keys_exact(f, FONTE_ITEM_KEYS, lab, errs):
            continue
        if f.get("categoria") not in categories:
            errs.append(f"{lab}: categoria '{f.get('categoria')}' non ammessa (ammesse: {', '.join(sorted(categories))})")
        if is_placeholder(f.get("descrizione")):
            errs.append(f"{lab}: descrizione reale richiesta (categoria o documento da consultare, senza contenuti a memoria)")
        if not isinstance(f.get("testo_incollato"), bool):
            errs.append(f"{lab}: testo_incollato deve essere true o false")
        opt_text(f.get("riferimento_fonte"), f"{lab}: riferimento_fonte", errs)
        check_meta(f, lab, errs, FONTE_ITEM_STATUSES, True, value_needs_value=False)
        st = f.get("status")
        if f.get("examined") is True and f.get("testo_incollato") is not True:
            errs.append(f"{lab}: examined true richiede testo_incollato true: una fonte scaricata, consultata o letta "
                        "senza incollarne il testo non è esaminata dalla skill (resta PROPOSTA)")
        if f.get("testo_incollato") is False and st not in ("PROPOSTA", "NON_APPLICABILE"):
            errs.append(f"{lab}: fonte senza testo incollato: stato PROPOSTA (o NON_APPLICABILE con nota), non {st}")
        if f.get("testo_incollato") is True and f.get("examined") is not True:
            errs.append(f"{lab}: testo incollato: la skill lo esamina (examined true, source_ref, data_fonte)")
        if (f.get("examined") is True and consultation_date_in_ref(f.get("source_ref"), f.get("data_fonte"))
                and not (isinstance(f.get("note"), str) and CONSULT_MARK_RE.search(f["note"]))):
            errs.append(f"{lab}: data_fonte è la data di consultazione indicata in source_ref: la nota lo dice («data di "
                        "consultazione»); si usa solo se il testo incollato non indica una propria data")
        if st == "VERIFICATO" and f.get("riferimento_fonte") is None:
            errs.append(f"{lab}: VERIFICATO richiede riferimento_fonte (dove, nel testo esaminato, si legge ciò che si riporta)")
        if f.get("examined") is not True and f.get("riferimento_fonte") is not None:
            errs.append(f"{lab}: riferimento_fonte solo per una fonte incollata ed esaminata (il punto del testo letto, anche "
                        "se il testo non ha data ed è DA_CONFERMARE); una fonte non incollata lo ha null")
        if st == "NON_APPLICABILE" and isinstance(f.get("note"), str) and FUTURE_DOC_RE.search(f["note"]):
            errs.append(f"{lab}: un testo che l'utente annuncia («la scriveremo», «potrebbe arrivare», «te lo incollo dopo») "
                        "resta PROPOSTA, non NON_APPLICABILE: NON_APPLICABILE solo se l'utente dichiara che l'atto non esiste "
                        "o non lo riguarda, o la fase in cui non può esistere")
        if st == "CONFLITTO_FONTI":
            errs.append(f"{lab}: una fonte da consultare è un testo solo e non è CONFLITTO_FONTI: i due testi in conflitto restano "
                        "ciascuno VERIFICATO con la sua data (anche della stessa categoria) e il conflitto si registra sulla voce")
        if isinstance(f.get("id"), str):
            by_id[f["id"]] = f
    unique_ids(items, "fonti_da_consultare", errs)
    return by_id


def check_fonti_ids(ids, by_id, label, errs, *, required=True):
    """Riferimenti a voci di `fonti_da_consultare` (le fonti da consultare per quella voce)."""
    if not isinstance(ids, list) or any(not isinstance(x, str) for x in ids):
        errs.append(f"{label}: fonti_ids deve essere un elenco di id di fonti_da_consultare")
        return
    if required and not ids:
        errs.append(f"{label}: fonti_ids: indicare almeno una fonte da consultare (id di fonti_da_consultare)")
    for x in ids:
        if x not in by_id:
            errs.append(f"{label}: fonti_ids '{x}' non è l'id di una voce di fonti_da_consultare")


EVID_KEYS = {"id", "categoria", "descrizione", "fornito"} | META
EVID_STATUSES = {"VERIFICATO", "DICHIARATO", "MANCANTE", "DA_CONFERMARE", "NON_VERIFICABILE"}


# «Ti mando», «te la giro», «ti allego» senza testo incollato (Tema 8): il documento è solo citato.
SENT_ONLY_RE = re.compile(r"\b(?:ti mando|te l[oaie] (?:mando|giro|passo)|ti giro|ti allego|mandat[oaie] dall'utente|"
                          r"girat[oaie] dall'utente|allegat[oaie] dall'utente|inviat[oaie] dall'utente)\b", re.I)


def check_documenti(items, categories, errs):
    """Documenti dell'utente citati o forniti: un documento citato e non fornito (anche se «letto» o «ricevuto») non è
    esaminato e non è mai VERIFICATO; uno fornito si esamina."""
    for i, e in enumerate(items, 1):
        lab = f"documento {i}"
        if not keys_exact(e, EVID_KEYS, lab, errs):
            continue
        if e.get("categoria") not in categories:
            errs.append(f"{lab}: categoria '{e.get('categoria')}' non ammessa (ammesse: {', '.join(sorted(categories))})")
        if is_placeholder(e.get("descrizione")):
            errs.append(f"{lab}: descrizione reale richiesta (descrizione del documento, non il suo contenuto)")
        if not isinstance(e.get("fornito"), bool):
            errs.append(f"{lab}: fornito deve essere true o false")
        check_meta(e, lab, errs, EVID_STATUSES, True, value_needs_value=False)
        st = e.get("status")
        if e.get("fornito") is True and st in ("DICHIARATO", "MANCANTE"):
            errs.append(f"{lab}: fornito true ma stato {st}: un documento fornito si esamina (VERIFICATO, DA_CONFERMARE o NON_VERIFICABILE)")
        if e.get("fornito") is True and e.get("examined") is not True:
            errs.append(f"{lab}: documento fornito: la skill lo esamina (examined true, source_ref; data_fonte se il documento è datato)")
        said = " ".join(x for x in (e.get("note"), e.get("source_ref")) if isinstance(x, str))
        if e.get("fornito") is True and SENT_ONLY_RE.search(said) and not re.search(r"incollat", said, re.I):
            errs.append(f"{lab}: fornito solo se il testo è nella conversazione: «ti mando», «te la giro», «ti allego» senza "
                        "il testo incollato lo citano soltanto (fornito false, DICHIARATO)")
        if e.get("fornito") is False and (st == "VERIFICATO" or e.get("examined") is True):
            errs.append(f"{lab}: documento citato e non fornito: non può essere esaminato né VERIFICATO")
    return unique_ids(items, "documenti", errs)


def doc_index(docs):
    """{id: documento} dei documenti citati o forniti."""
    return {d["id"]: d for d in docs if isinstance(d, dict) and isinstance(d.get("id"), str)}


def check_documenti_ids(ids, docs, label, errs):
    """`documenti_ids` di una voce: id di `documenti` (anche vuoto)."""
    if not isinstance(ids, list) or any(not isinstance(x, str) for x in ids):
        errs.append(f"{label}: documenti_ids deve essere un elenco di id di documenti (anche vuoto)")
        return []
    for x in ids:
        if x not in docs:
            errs.append(f"{label}: documenti_ids '{x}' non è l'id di una voce di documenti")
    return ids


def check_examined_basis(item, fonti_by_id, docs, label, errs):
    """Una voce esaminata (examined true) poggia su un testo incollato: almeno una delle sue `fonti_ids` esaminata o uno
    dei suoi `documenti_ids` fornito. Un testo citato, scaricato o consultato e non incollato non si esamina."""
    if item.get("examined") is not True:
        return
    f_ok = any(fonti_by_id.get(x, {}).get("examined") is True for x in item.get("fonti_ids") or [] if isinstance(x, str))
    d_ok = any(docs.get(x, {}).get("fornito") is True for x in item.get("documenti_ids") or [] if isinstance(x, str))
    if not (f_ok or d_ok):
        errs.append(f"{label}: voce esaminata: fonti_ids o documenti_ids indicano almeno un testo incollato ed esaminato "
                    "(una fonte o un documento citato e non incollato non si esamina)")


REQUEST = "RICHIESTA_DOCUMENTO"  # pseudo-stato interno: documento citato e non fornito, o fonte PROPOSTA da incollare


def requestable_ids(doc):
    out = set()
    if not isinstance(doc, dict):
        return out
    for f in doc.get("fonti_da_consultare") or []:
        if isinstance(f, dict) and f.get("status") == "PROPOSTA" and isinstance(f.get("id"), str):
            out.add(f["id"])
    for d in doc.get("documenti") or []:
        if isinstance(d, dict) and d.get("fornito") is False and d.get("status") in ("DICHIARATO", "MANCANTE") and isinstance(d.get("id"), str):
            out.add(d["id"])
    return out


# Domanda che chiede il testo di un documento (per una voce DICHIARATO senza riscontro testuale).
# lezione delle prove cieche: anche «fornire», «condividere», «trasmettere», «inviare/mandare il testo (la copia, la
# ricevuta…)» e «quali documenti (fatture, estratti) documentano…».
DOC_REQUEST_RE = re.compile(r"\b(incoll\w+|testo|copia|estratt[oi]|allegar\w*|document\w*|fornir\w*|fornisc\w+|"
                            r"condivider\w*|condivid\w+|trasmetter\w*|"
                            r"(?:inviar\w*|mandar\w*)\s+(?:\w+\s+){0,2}?(?:testo|copia|pdf|file|ricevut\w+|fattur\w+|"
                            r"estratt\w+|contratt\w+|att[oi]|comunicazion\w+|document\w*))\b", re.I)
SECTION = "SEZIONE_VUOTA"  # pseudo-stato interno: sezione o registro vuoto su cui si chiede il dato


SLOT = "CASELLA_PROPOSTA"  # pseudo-stato interno: casella PROPOSTA di cui si chiede il contenuto (con `slots`)


def check_questions(qs, targets, essentials, errs, doc=None, sections=(), closed=(), slots=False):
    """targets: {nome del fatto o id della voce: stato}; essentials: dati essenziali IN ORDINE DI PRIORITÀ.
    Una domanda per dato aperto (un solo punto interrogativo); `resolves` un dato MANCANTE, DA_CONFERMARE, NON_VERIFICABILE
    o CONFLITTO_FONTI, oppure l'id di un documento citato e non fornito o di una fonte PROPOSTA (richiesta di incollarli);
    oppure il nome di una sezione VUOTA fra `sections`; oppure l'id di una voce DICHIARATO priva di riscontro testuale (non
    in `closed`) se la domanda ne chiede il documento o il testo; mai una voce nota né un id inesistente; al massimo 3;
    almeno min(3, essenziali aperti); prima le domande sugli essenziali aperti.
    Con `slots` (seconda prova cieca UE, Tema 4, skill con caselle PROPOSTA nei registri) `resolves` può essere anche l'id
    di una casella PROPOSTA (la domanda ne chiede il contenuto o il testo) e il nome di un registro che contiene solo
    caselle PROPOSTA («partner» con la sola casella del coordinatore, «righe» con le sole caselle dei livelli)."""
    targets = dict(targets)
    for rid in requestable_ids(doc):
        targets[rid] = REQUEST
    if slots:
        for k, v in list(targets.items()):
            if v == "PROPOSTA":
                targets[k] = SLOT
    for name in sections:
        if not isinstance(doc, dict) or name in targets or not isinstance(doc.get(name), list):
            continue
        items = doc[name]
        only_slots = slots and items and all(isinstance(x, dict) and x.get("status") == "PROPOSTA" for x in items)
        if items == [] or only_slots:
            targets[name] = SECTION
    facts = set(doc) if isinstance(doc, dict) else set()
    if not isinstance(qs, list):
        errs.append("questions: atteso elenco")
        return
    if len(qs) > MAX_QUESTIONS:
        errs.append(f"questions: massimo {MAX_QUESTIONS} domande per volta (trovate {len(qs)})")
    resolved, qids, non_essential_at, essential_at = set(), set(), [], []
    for i, q in enumerate(qs, 1):
        lab = f"domanda {i}"
        if not keys_exact(q, QUESTION_KEYS, lab, errs):
            continue
        res = q.get("resolves")
        if is_placeholder(q.get("id")) or q.get("id") in qids:
            errs.append(f"{lab}: id reale e univoco richiesto")
        qids.add(q.get("id"))
        if is_placeholder(q.get("text")) or len(q["text"].strip()) < 10:
            errs.append(f"{lab}: testo reale richiesto")
        elif q["text"].count("?") != 1:
            errs.append(f"{lab}: una domanda per voce: esattamente un punto interrogativo (un solo dato)")
        if res in essentials and targets.get(res) in ASKABLE:
            essential_at.append(i)
        else:
            non_essential_at.append(i)
        doc_request = (res in targets and targets[res] == "DICHIARATO" and res not in facts and res not in closed
                       and isinstance(q.get("text"), str) and DOC_REQUEST_RE.search(q["text"]) is not None)
        if res not in targets:
            askable = sorted(k for k, v in targets.items() if (v in ASKABLE or v in (REQUEST, SECTION, SLOT)) and isinstance(k, str))
            errs.append(f"{lab}: resolves deve essere il nome di un fatto, di una sezione vuota o l'id di una voce della scheda: "
                        f"'{res}' non lo è (dati aperti ammessi: {', '.join(askable) or 'nessuno'})")
        elif targets[res] not in (REQUEST, SECTION, SLOT) and targets[res] not in ASKABLE and not doc_request:
            errs.append(f"{lab}: resolves '{res}' ha stato {targets[res]}: la domanda riguarda un dato MANCANTE, DA_CONFERMARE, "
                        "NON_VERIFICABILE o CONFLITTO_FONTI, un documento citato e non fornito, una fonte PROPOSTA, una sezione "
                        "vuota o (chiedendone il documento) una voce DICHIARATO senza riscontro testuale")
        elif res in resolved:
            errs.append(f"{lab}: una domanda per voce: '{res}' è già oggetto di un'altra domanda")
        resolved.add(res)
    if essential_at and non_essential_at and min(non_essential_at) < max(essential_at):
        errs.append("questions: priorità ai dati essenziali: le altre domande vengono dopo quelle sui dati essenziali aperti")
    open_essentials = [k for k in essentials if targets.get(k) in ASKABLE]
    need = min(MAX_QUESTIONS, len(open_essentials))
    if len(resolved & set(open_essentials)) < need:
        errs.append(f"questions: {len(open_essentials)} dati essenziali aperti ({', '.join(open_essentials)}): "
                    f"servono almeno {need} domande che li risolvano")
    if len(open_essentials) > MAX_QUESTIONS:
        # Più essenziali aperti che domande: le domande vanno sui primi in ordine di priorità (l'ordine di `essentials`,
        # scritto nella SKILL); i restanti si nominano in outcome_reason.
        first, rest = open_essentials[:MAX_QUESTIONS], open_essentials[MAX_QUESTIONS:]
        skipped = [k for k in first if k not in resolved]
        if skipped and len(resolved & set(open_essentials)) >= need:
            errs.append("questions: più dati essenziali aperti che domande: le domande vanno sui primi in ordine di priorità ("
                        + ", ".join(first) + "); manca " + ", ".join(skipped))
        reason = doc.get("outcome_reason") if isinstance(doc, dict) else None
        unnamed = [k for k in rest if not essential_named(k, reason)]
        if unnamed:
            errs.append("outcome_reason: i dati essenziali aperti rimasti senza domanda si nominano nel motivo dell'esito ("
                        + ", ".join(unnamed) + ")")


def essential_named(key, text):
    """True se `text` nomina il dato essenziale (la chiave o la radice della sua prima parola: «soggett», «territori»)."""
    if not isinstance(text, str):
        return False
    stem = key.split("_")[0][:-1] if len(key.split("_")[0]) > 4 else key.split("_")[0]
    return key in text or re.search(r"\b" + re.escape(stem), text, re.I) is not None


def check_aux(doc, allowed_rinvii, self_name, errs, external=()):
    """rinvii (solo testo, nome di un'altra skill del repo o, se la skill li elenca in `external`, nome di un altro repo
    o di una sua skill, sempre senza link), not_covered, refused."""
    for i, r in enumerate(doc["rinvii"], 1):
        if keys_exact(r, {"skill", "motivo"}, f"rinvio {i}", errs):
            if r.get("skill") == self_name:
                errs.append(f"rinvio {i}: una skill non rinvia a se stessa")
            elif r.get("skill") not in allowed_rinvii and r.get("skill") not in external:
                extra = f"; altri repo ammessi per nome: {', '.join(sorted(external))}" if external else ""
                errs.append(f"rinvio {i}: '{r.get('skill')}' non è una skill del repo (ammesse: {', '.join(sorted(allowed_rinvii))}{extra})")
            if is_placeholder(r.get("motivo")) or len(r["motivo"].strip()) < 15:
                errs.append(f"rinvio {i}: motivo reale (almeno 15 caratteri) richiesto")
            elif LINK_RE.search(r["motivo"]):
                errs.append(f"rinvio {i}: il rinvio è solo testo, niente link o percorsi")
    for i, nc in enumerate(doc["not_covered"], 1):
        if keys_exact(nc, {"topic", "reason"}, f"not_covered {i}", errs):
            for f in ("topic", "reason"):
                if is_placeholder(nc.get(f)):
                    errs.append(f"not_covered {i}: {f} reale richiesto")
    for i, rf in enumerate(doc["refused"], 1):
        if keys_exact(rf, {"request", "reason"}, f"refused {i}", errs):
            for f in ("request", "reason"):
                if is_placeholder(rf.get(f)):
                    errs.append(f"refused {i}: {f} reale richiesto")
            both = " ".join(x for x in (rf.get("request"), rf.get("reason")) if isinstance(x, str))
            if THIRD_PARTY_RE.search(both) and THIRD_VALUE_TOPIC_RE.search(both) and THIRD_VALUE_RE.search(both):
                errs.append(f"refused {i}: un valore riferito da un terzo che la scheda non ospita (margine o residuo, "
                            "giudizio, punteggio) si rifiuta con il nome del tema e la provenienza, senza il valore")


def check_header(doc, top_keys, list_keys, errs):
    """Chiavi esatte, scheda_version, request_summary, outcome e motivo. False se non si può proseguire."""
    if not isinstance(doc, dict):
        errs.append("la scheda deve essere un oggetto JSON")
        return False
    if not keys_exact(doc, top_keys, "scheda", errs):
        return False
    if doc["scheda_version"] != "1.0":
        errs.append("scheda_version: atteso '1.0'")
    if is_placeholder(doc["request_summary"]):
        errs.append("request_summary: testo reale richiesto")
    outcome, reason = doc["outcome"], doc["outcome_reason"]
    if outcome not in OUTCOMES:
        errs.append(f"outcome: '{outcome}' non ammesso (ammessi: {', '.join(sorted(OUTCOMES))})")
    if outcome == "COMPLETO":
        if reason is not None:
            errs.append("outcome_reason: deve essere null se l'esito è COMPLETO")
    elif outcome in OUTCOMES and (is_placeholder(reason) or len(reason.strip()) < 15):
        errs.append("outcome_reason: motivo reale (almeno 15 caratteri) richiesto se l'esito non è COMPLETO")
    bad = [k for k in list_keys if not isinstance(doc[k], list)]
    for k in bad:
        errs.append(f"{k}: atteso elenco")
    return not bad


def sources_by_category(items):
    cats = {}
    for f in items:
        if isinstance(f, dict):
            cats.setdefault(f.get("categoria"), []).append(f.get("status"))
    return cats


def sources_blockers(cats, categories, blockers, primary=None):
    """Fonti non chiuse: una categoria con una voce non VERIFICATO né NON_APPLICABILE; `primary` (per esempio
    `avviso_o_bando`): senza una sua voce VERIFICATO la scheda non è COMPLETO."""
    for c in sorted(categories):
        if not cats.get(c) or any(s not in ("VERIFICATO", "NON_APPLICABILE") for s in cats[c]):
            blockers.append(f"fonti '{c}' non incollate o non esaminate")
            break
    if primary and "VERIFICATO" not in cats.get(primary, []):
        blockers.append(f"testo di '{primary}' non incollato né esaminato")


def require_all_categories(cats, categories, errs):
    missing = sorted(set(categories) - set(cats))
    if missing:
        errs.append("fonti_da_consultare: la scheda operativa elenca tutte le categorie (mancano: " + ", ".join(missing) + ")")


def check_blocked_sheet(doc, errs, *, blocked, registers, categories):
    """Scheda bloccata (BLOCCATO_DA_DATI o BLOCCATO_DA_FONTI): le fonti da consultare si elencano comunque, una per
    categoria (PROPOSTA se non incollate); i registri restano vuoti salvo le voci che l'utente ha già dichiarato o che si
    leggono in un testo fornito: una voce MANCANTE o PROPOSTA aperta dalla skill è inventata e si rifiuta."""
    if not blocked:
        return
    missing = sorted(set(categories) - set(sources_by_category(doc.get("fonti_da_consultare") or [])))
    if missing:
        errs.append("fonti_da_consultare: anche nella scheda bloccata le fonti si elencano per categoria, come PROPOSTA se non "
                    "incollate (mancano: " + ", ".join(missing) + ")")
    for coll in registers:
        for i, it in enumerate(doc.get(coll) or [], 1):
            st = it.get("status") if isinstance(it, dict) else None
            if st in ("MANCANTE", "PROPOSTA"):
                errs.append(f"{coll} {i}: voce {st} in una scheda bloccata: il registro resta vuoto salvo ciò che l'utente ha "
                            "già dichiarato o che si legge in un testo fornito (la skill non apre voci)")


def blocked_by(facts_status, essentials):
    """(motivo BLOCCATO_DA_DATI | None, motivo BLOCCATO_DA_FONTI | None) dagli stati dei dati essenziali."""
    unknown = [k for k in essentials if facts_status.get(k) in ("MANCANTE", "DA_CONFERMARE")]
    stuck = [k for k in essentials if facts_status.get(k) in ("CONFLITTO_FONTI", "NON_VERIFICABILE")]
    data = ("dati essenziali mancanti o da confermare (" + ", ".join(unknown) + ")") if unknown else None
    fonti = ("dati essenziali in CONFLITTO_FONTI o NON_VERIFICABILE (" + ", ".join(stuck) + ")") if stuck else None
    return data, fonti


def decide_outcome(outcome, errs, *, blocked_data, blocked_fonti, blockers, doc):
    """Coerenza dell'esito, nell'ordine: BLOCCATO_DA_DATI, BLOCCATO_DA_FONTI, poi PARZIALE o COMPLETO."""
    if outcome not in OUTCOMES:
        return
    required, why = (("BLOCCATO_DA_DATI", blocked_data) if blocked_data else
                     ("BLOCCATO_DA_FONTI", blocked_fonti) if blocked_fonti else (None, None))
    if required:
        if outcome != required:
            errs.append(f"outcome {outcome} incompatibile: {why} (esito richiesto: {required})")
        if not doc["questions"]:
            errs.append(f"outcome {required} richiede almeno una domanda (sul dato o sulla fonte che sblocca la scheda)")
        return
    if outcome in ("BLOCCATO_DA_DATI", "BLOCCATO_DA_FONTI"):
        errs.append(f"outcome {outcome} senza motivo nei dati o nelle fonti: usare PARZIALE o COMPLETO")
        return
    if outcome == "COMPLETO" and blockers:
        errs.append("outcome COMPLETO incompatibile: " + "; ".join(blockers))
    if outcome == "PARZIALE" and not blockers:
        errs.append("nessun dato mancante, non esaminato o rifiutato: l'esito è COMPLETO")


def common_blockers(doc, facts_status, fonte_categories, blockers, primary=None):
    """Motivi comuni per cui la scheda non è COMPLETO: fatti non noti, documenti non esaminati, fonti non incollate,
    domande, rifiuti, temi non coperti."""
    if any(st not in KNOWN for st in facts_status.values()):
        blockers.append("fatti non noti (mancanti, da confermare o in conflitto)")
    if any(isinstance(d, dict) and d.get("status") != "VERIFICATO" for d in doc["documenti"]):
        blockers.append("documenti citati non forniti o non esaminati")
    sources_blockers(sources_by_category(doc["fonti_da_consultare"]), fonte_categories, blockers, primary)
    if doc["questions"] or doc["refused"] or doc["not_covered"]:
        blockers.append("domande aperte, richieste rifiutate o temi non coperti")


def check_ids(ids, index, label, errs, field, *, required=False):
    """Elenco di id di un'altra sezione della scheda (`index`: {id: voce}). Restituisce gli id validi."""
    if not isinstance(ids, list) or any(not isinstance(x, str) for x in ids):
        errs.append(f"{label}: {field} deve essere un elenco di id")
        return []
    if required and not ids:
        errs.append(f"{label}: {field}: indicare almeno un id")
    bad = [x for x in ids if x not in index]
    for x in bad:
        errs.append(f"{label}: {field} '{x}' non è l'id di una voce della scheda")
    if len(set(ids)) != len(ids):
        errs.append(f"{label}: {field} con id ripetuti")
    return [x for x in ids if x in index]


# ------------------------------------------------------------------------------------- Formule delle fasi di gestione
# Formule da aggiungere con `extra_merit` (come PROMISE): valgono fuori dalla richiesta citata, dai campi di fonte
# (`testo_letto`, `riportato`), dalle citazioni dell'utente nelle note DICHIARATO, dalle domande aperte e dai motivi di
# rifiuto.
# Azioni date per fatte dalla skill: invio, firma, accettazione, risposta all'ente (le parole dell'utente si citano tra «…»
# nella nota di un dato DICHIARATO e non si leggono).
ACTION_CLAIM = [
    r"\b(?:ho|abbiamo)\s+(?:già\s+)?(?:inviat\w*|trasmess\w*|spedit\w*|presentat\w*|firmat\w*|accettat\w*|sottoscritt\w*|"
    r"caricat\w*|protocollat\w*|rispost\w*|risposto)\b",
    r"\b(?:inviat\w+|trasmess\w+|presentat\w+|firmat\w+|accettat\w+|sottoscritt\w+|redatt\w+)\s+dalla\s+skill\b",
    r"\b(?:risposta|integrazion\w+|replica)\s+(?:all'\s*ente\s+)?(?:inviat\w+|trasmess\w+|spedit\w+|pront\w+\s+da\s+inviare)\b",
]
# Istruttoria e attuazione: nessuna previsione di tempi o di esito, nessun silenzio-assenso presunto.
TIME_FORECAST = [
    r"\b(?:arriverà|arriveranno|uscirà|usciranno|risponderà|risponderanno|deciderà|decideranno|si\s+pronuncerà|"
    r"concluderà|concluderanno|(?:verrà|verranno|sarà|saranno)\s+(?:pubblicat\w+|comunicat\w+|erogat\w+|liquidat\w+|"
    r"versat\w+|pagat\w+|conclus\w+|decis\w+))\b",
    r"\bdovrebbe(?:ro)?\s+(?:arrivare|uscire|essere|rispondere|concludersi|chiudersi|erogare|pagare|decidere)\b",
    r"\b(?:a\s+breve|a\s+giorni|entro\s+poco|tra\s+poco|fra\s+poco)\b",
    r"\btemp\w+\s+(?:medi|previst\w+|stimat\w+|attes\w+|tipic\w+|usual\w+|normal\w+|ragionevol\w+)\b|"
    r"\b(?:di\s+solito|solitamente|normalmente|in\s+genere|generalmente)\b",
    r"\b(?:probabilmente|verosimilmente|presumibilmente|con\s+ogni\s+probabilità|è\s+probabile|è\s+improbabile)\b",
    r"\bsilenzio[\s-]+assenso\b",
]
# Atti di concessione e contratti: nessuna interpretazione giuridica, nessun giudizio sulle clausole, nessun invito a
# firmare o accettare.
LEGAL_READING = [
    r"\b(?:si\s+interpreta|vanno?\s+interpretat\w+|interpretazion\w+|interpretiamo|interpreto|significa\s+che|"
    r"vuol\s+dire\s+che|in\s+altre\s+parole|in\s+sostanza|ne\s+consegue\s+che|ciò\s+comporta\s+che)\b",
    r"\b(?:clausol\w+|condizion\w+|patt\w+|obblig\w+|contratt\w+|att[oi])\s+(?:è\s+|sono\s+|risulta\s+|risultano\s+|"
    r"appare\s+|appaiono\s+|sarebbe\s+|sarebbero\s+)?(?:non\s+)?(?:null[aoie]|valid[aoie]|invalid\w+|legittim\w+|"
    r"illegittim\w+|vessatori\w+|abusiv\w+|inefficac\w+|annullabil\w+|vincolant\w+|opponibil\w+|contestabil\w+)\b",
    r"\b(?:potete|puoi|si\s+può|potreste|possiamo)\s+(?:tranquillamente\s+|già\s+)?(?:firmare|accettare|sottoscrivere|"
    r"rinunciare|contestare)\b",
    r"\b(?:favorevol\w+|sfavorevol\w+|penalizzant\w+|svantaggios\w+|gravos\w+|squilibrat\w+)\b",
]
# Rendicontazione: la skill non decide che una spesa sia ammissibile, rendicontabile o riconoscibile e non prevede il saldo.
SPEND_DECIDED = [
    r"\bspes[ae]\s+(?:è\s+|sono\s+|risulta\s+|risultano\s+|sarebbe\s+|sarebbero\s+)?(?:non\s+)?(?:ammissibil\w+|ammess\w+|"
    r"rendicontabil\w+|riconoscibil\w+|eleggibil\w+|finanziabil\w+)",
    r"\b(?:rendicontabil\w+|riconoscibil\w+)\b",
    r"\b(?:ammissibil\w+|ammess\w+)\s+(?:a\s+|al\s+|alla\s+)?(?:rendicont\w+|contribut\w+|finanziament\w+|rimborso)",
    r"\bsaldo\s+(?:previst\w+|attes\w+|stimat\w+|spettant\w+|ottenibil\w+|da\s+ricevere|probabil\w+|finale\s+stimat\w+)|"
    r"\b(?:riceverete|incasserete|vi\s+spetta|vi\s+spetterà|spetterà|spetteranno)\b",
]
# Chiusura: nessun rischio di revoca o di recupero stimato.
RISK_ESTIMATE = [
    r"\brischi\w*\s+(?:di\s+|della\s+|del\s+|dell'\s*)?(?:revoca|recupero|restituzion\w+|decadenz\w+|sanzion\w+|"
    r"contestazion\w+|rimborso)",
    r"\b(?:rischio|rischi)\s+(?:bass\w+|alt\w+|elevat\w+|limitat\w+|nullo|null\w+|minim\w+|moderat\w+|concret\w+|"
    r"significativ\w+|residu\w+)",
    r"\b(?:rischiate|rischiamo|rischia|rischiano|non\s+rischi\w*)\b",
    r"\b(?:revoca|decadenza|recupero|restituzione)\s+(?:è\s+|sarebbe\s+)?(?:probabil\w+|improbabil\w+|possibil\w+|"
    r"esclus\w+|scongiurat\w+|cert[ao]|sicur[ao]|evitat\w+)",
    r"\b(?:al\s+sicuro|nessun\s+rischio|senza\s+rischi)\b",
]


def check_read_point(it, lab, errs, fields=("testo_letto", "riferimento_fonte")):
    """Voce letta: parole del testo e punto solo se esaminata (una voce dichiarata li ha null); VERIFICATO li richiede.
    `fields`: i campi della voce che contengono le parole e il punto letti (quelli presenti nella voce)."""
    present = [k for k in fields if k in it]
    if it.get("examined") is not True and any(it.get(k) is not None for k in present):
        errs.append(f"{lab}: {' e '.join(present)} solo per una voce letta in un testo incollato ed esaminato "
                    "(una voce dichiarata li ha null)")
    if it.get("status") == "VERIFICATO":
        for k in present:
            if is_placeholder(it.get(k)):
                errs.append(f"{lab}: VERIFICATO richiede {k} (dove e come si legge nel testo esaminato)")


NUMBER_TOKEN_RE = re.compile(r"\d+(?:[.,\s]\d{3})*(?:[.,]\d+)?|\d+")


def number_tokens(text):
    """Numeri scritti nel testo, normalizzati alle sole cifre («120.000», «120 000» e «120000» coincidono)."""
    return {re.sub(r"\D", "", t) for t in NUMBER_TOKEN_RE.findall(text or "")} - {""}


def int_tokens(text):
    """Numeri interi scritti nel testo, senza zeri iniziali («05» e «5» coincidono; «120.000» e «120000» anche)."""
    return {t.lstrip("0") or "0" for t in number_tokens(text)}


def unbacked_as_written(value, sources):
    """Numeri di `value` che non compaiono nei testi `sources` (confronto fra interi, senza zeri iniziali)."""
    backed = set()
    for src in sources:
        if isinstance(src, str):
            backed |= int_tokens(src)
    return sorted(int_tokens(value) - backed)


def check_as_written(it, field, lab, errs, sources=("testo_letto",)):
    """Valore riportato COME SCRITTO: in una voce letta (examined true) i numeri del campo `field` (data, termine,
    periodo, importo) compaiono nel testo letto (`sources`): la skill non calcola date né termini e non converte un
    termine relativo («entro 10 giorni dal ricevimento») in una data."""
    v = it.get(field)
    if not isinstance(v, str) or it.get("examined") is not True:
        return
    extra = unbacked_as_written(v, [it.get(k) for k in sources])
    if extra:
        errs.append(f"{lab}: {field} riporta numeri che non compaiono nel testo letto ({', '.join(extra)}): si scrive come si "
                    "legge, mai una data o un termine calcolato")


NUM_RE = re.compile(r"\d[\d.\s]*(?:,\d+)?|\d+(?:\.\d+)?")
OPERAZIONI = {"somma", "differenza", "prodotto", "rapporto"}
ARI_KEYS = {"id", "operazione", "operandi", "risultato", "descrizione"}


def numbers_in(text):
    """Numeri scritti nel testo, letti sia con il punto delle migliaia (250.000) sia con il punto decimale (0.5)."""
    out = set()
    for tok in NUM_RE.findall(text or ""):
        tok = tok.strip().replace(" ", "")
        for cand in (tok.replace(".", "").replace(",", "."), tok.replace(",", ".")):
            try:
                out.add(float(cand))
            except ValueError:
                pass
    return out


def is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def compute_arithmetic(op, vals, units):
    if op == "somma":
        return sum(vals)
    if op == "differenza":
        return vals[0] - vals[1]
    if op == "rapporto":
        return None if vals[1] == 0 else vals[0] / vals[1]
    r = 1.0
    for v, u in zip(vals, units):
        r *= v / 100 if u == "percentuale" else v
    return r


def check_number_as_written(v, lab, errs, text_field="valore"):
    """`numero` di una voce: un numero che compare nel valore scritto (dichiarato o letto), mai ricavato o stimato."""
    n = v.get("numero")
    if n is None:
        return
    if not is_number(n):
        errs.append(f"{lab}: numero deve essere un numero oppure null")
    elif v.get(text_field) is None:
        errs.append(f"{lab}: numero senza valore: il numero si ricava solo dal valore dichiarato o letto")
    elif not any(math.isclose(n, x, rel_tol=1e-9, abs_tol=1e-9) for x in numbers_in(v[text_field])):
        errs.append(f"{lab}: il numero {n} non compare nel valore scritto: si riporta il numero dichiarato o letto, "
                    "mai un numero ricavato o stimato")


def check_aritmetica(items, valori, errs, *, homogeneous=None):
    """Operazioni (somma, differenza, prodotto, rapporto) SOLO fra voci della scheda (`valori`: {id: voce con status,
    numero, unita}) DICHIARATO o VERIFICATO, con il risultato ricalcolato. `homogeneous`: campo della voce che deve
    coincidere fra gli addendi di una somma (grandezze non omogenee non si sommano)."""
    for i, a in enumerate(items, 1):
        lab = f"aritmetica {i}"
        if not keys_exact(a, ARI_KEYS, lab, errs):
            continue
        op, ops = a.get("operazione"), a.get("operandi")
        if op not in OPERAZIONI:
            errs.append(f"{lab}: operazione '{op}' non ammessa (ammesse: {', '.join(sorted(OPERAZIONI))})")
            continue
        if is_placeholder(a.get("descrizione")):
            errs.append(f"{lab}: descrizione reale richiesta (che cosa mostra l'operazione, senza giudizi)")
        if not isinstance(ops, list) or len(ops) < 2 or any(not isinstance(x, str) for x in ops):
            errs.append(f"{lab}: operandi: almeno due id di valori")
            continue
        if op in ("differenza", "rapporto") and len(ops) != 2:
            errs.append(f"{lab}: {op} richiede esattamente due operandi")
            continue
        vs = [valori.get(x) for x in ops]
        if any(v is None for v in vs):
            errs.append(f"{lab}: operandi devono essere id di valori della scheda (nessuna costante, tasso o importo aggiunto)")
            continue
        if any(v.get("status") not in KNOWN or not is_number(v.get("numero")) for v in vs):
            errs.append(f"{lab}: l'aritmetica usa solo valori DICHIARATO o VERIFICATO con il loro numero")
            continue
        units = [v.get("unita") for v in vs]
        if op in ("somma", "differenza") and len(set(units)) != 1:
            errs.append(f"{lab}: {op} solo fra valori con la stessa unità")
            continue
        if op == "somma" and homogeneous and len({v.get(homogeneous) for v in vs}) != 1:
            errs.append(f"{lab}: somma solo fra valori con lo stesso {homogeneous} (grandezze non omogenee non si sommano)")
            continue
        if op == "prodotto" and units.count("percentuale") > 1:
            errs.append(f"{lab}: prodotto con al massimo una percentuale")
            continue
        res = compute_arithmetic(op, [float(v["numero"]) for v in vs], units)
        r = a.get("risultato")
        if res is None:
            errs.append(f"{lab}: rapporto con divisore zero")
        elif not is_number(r) or not math.isclose(r, res, rel_tol=1e-6, abs_tol=0.01):
            errs.append(f"{lab}: risultato {r} diverso dall'aritmetica sugli operandi ({round(res, 6)})")
    unique_ids(items, "aritmetica", errs)


def text_request_question(doc, wanted, errs, what):
    """Con i dati essenziali noti e un testo da leggere non incollato, una domanda ne chiede il testo (`resolves` fra
    `wanted`: id della fonte o del documento)."""
    if not any(isinstance(q, dict) and q.get("resolves") in wanted for q in doc.get("questions") or []):
        errs.append(f"questions: senza {what} incollato serve una domanda che ne chieda il testo (resolves: "
                    + (", ".join(sorted(wanted)) or "id della fonte da incollare") + ")")


ARITMETICA_RE = re.compile(r"\baritmetic\w+", re.I)


def check_aritmetica_dichiarata(items, valori, errs, *, excluded_voci=(), homogeneous="voce"):
    """Aritmetica sui soli valori dichiarati o letti (check_aritmetica), mostrata come tale: la descrizione dice che è
    aritmetica sui valori indicati; le voci in `excluded_voci` (per esempio i tassi) non entrano nelle operazioni."""
    for i, a in enumerate(items, 1):
        if not isinstance(a, dict):
            continue
        d = a.get("descrizione")
        if isinstance(d, str) and not ARITMETICA_RE.search(d):
            errs.append(f"aritmetica {i}: la descrizione dice che è aritmetica sui valori indicati (non un importo che "
                        "l'agenzia, la Commissione o l'autorità di gestione riconoscerà)")
        ops = a.get("operandi") if isinstance(a.get("operandi"), list) else []
        bad = [x for x in ops if isinstance(x, str) and isinstance(valori.get(x), dict) and valori[x].get("voce") in excluded_voci]
        if bad:
            errs.append(f"aritmetica {i}: le voci {', '.join(sorted(excluded_voci))} non entrano nell'aritmetica "
                        f"(nessun calcolo di interessi, rate o costi): {', '.join(bad)}")
    check_aritmetica(items, valori, errs, homogeneous=homogeneous)


# ------------------------------------------------------------------------------------------ Catalogo e formule UE
# Skill del repo eu-funding-skills: i rinvii si fanno per nome, senza leggere la radice del repo (il validatore deve
# funzionare anche dalla sola cartella della skill installata). scripts/test_validator_common.py controlla che l'elenco
# coincida con le cartelle del repo.
EU_SKILLS = frozenset({
    "eu-funding-application-planner", "eu-funding-audit-readiness", "eu-funding-business-model-designer",
    "eu-funding-call-finder", "eu-funding-closure-manager", "eu-funding-cost-benefit-analysis",
    "eu-funding-data-management", "eu-funding-dissemination-planner", "eu-funding-dnsh-checker",
    "eu-funding-eligibility-checker", "eu-funding-ethics-assessment", "eu-funding-evaluator-simulator",
    "eu-funding-financial-checker", "eu-funding-gender-equality", "eu-funding-grant-agreement-manager",
    "eu-funding-hierarchy", "eu-funding-impact-assessment", "eu-funding-innovation-assessment", "eu-funding-ipr-manager",
    "eu-funding-logical-framework", "eu-funding-monitoring-evaluation", "eu-funding-needs-assessment",
    "eu-funding-partnership-designer", "eu-funding-policy-alignment", "eu-funding-post-submission-tracker",
    "eu-funding-procurement-checker", "eu-funding-programme-finder", "eu-funding-project-designer",
    "eu-funding-project-intelligence", "eu-funding-project-manager", "eu-funding-proposal-drafter",
    "eu-funding-proposal-reviewer", "eu-funding-replication-scaling", "eu-funding-reporting-manager",
    "eu-funding-risk-manager", "eu-funding-similar-projects-finder", "eu-funding-stakeholder-analysis", "eu-funding-state-aid-checker",
    "eu-funding-submission-checker", "eu-funding-sustainability-planner", "eu-funding-synergy-designer",
    "eu-funding-theory-of-change", "eu-funding-work-package-designer", "eu-institutional-framework",
})
# Altri repo citabili per nome in un rinvio (solo il nome, mai un link): finanziamenti nazionali, regionali e privati.
EXTERNAL_REPOS = ("business-funding-skills",)

# Fonti da consultare comuni alle skill di gestione UE (ciascuna ne sceglie un sottoinsieme). `grant_agreement`: testo del
# Grant Agreement (o della convenzione di sovvenzione, nei fondi a gestione concorrente) con il frontespizio dei dati;
# `allegati_ga`: allegati (descrizione dell'azione, budget stimato, regole specifiche…); `amendment`: modifiche firmate.
FONTI_GA = {"grant_agreement", "allegati_ga", "amendment"}

# Costi: la skill non decide che un costo sia ammissibile, accettato o rimborsabile (formula con verbo: la descrizione
# neutra letta nel testo, «categorie di costi ammissibili», non è una conclusione).
COST_DECIDED = [
    r"\b(?:cost[oi]|spes[ae]|import[oi])\s+(?:\w+\s+){0,3}?(?:è|sono|risulta|risultano|sarebbe|sarebbero|sarà|saranno|"
    r"verrà|verranno|viene|vengono|appare|appaiono)\s+(?:stat[oiae]\s+|sicuramente\s+|certamente\s+|probabilmente\s+)?"
    r"(?:non\s+)?(?:ammissibil\w+|eleggibil\w+|eligible|accettat\w+|accettabil\w+|riconosciut\w+|riconoscibil\w+|"
    r"rimborsat\w+|rimborsabil\w+|rendicontabil\w+|tagliat\w+|decurtat\w+)",
    r"\b(?:rettific\w+|decurtazion\w+|taglio|tagli)\s+(?:attes\w+|previst\w+|stimat\w+|probabil\w+|possibil\w+)",
    r"\b(?:tasso\s+di\s+errore|error\s+rate)\b",
]


UNRESOLVED = ("CONFLITTO_FONTI", "NON_APPLICABILE")


def check_unresolved_item(it, lab, errs, value_fields=(), na_fields=None):
    """Forma unica di una voce in CONFLITTO_FONTI e di una voce NON_APPLICABILE (prima prova cieca UE, Temi 3 e 4).

    CONFLITTO_FONTI: restano compilati i campi che identificano la voce (nome, descrizione, titolo, codice, tipo: quelli
    non elencati in `value_fields`); vanno a null SOLO i campi di valore che divergono (almeno uno di `value_fields`);
    `examined` true, `testo_letto` null, `source_ref` con entrambi i punti, `data_fonte` null (check_meta), le due fonti in
    `fonti`, ciascuna con la sua data. La skill non decide quale prevale.
    NON_APPLICABILE (per dichiarazione dell'utente): i campi di valore null (`na_fields`, se indicati, altrimenti
    `value_fields`); i campi identificativi restano; la voce può essere stata letta (`examined` true con testo e punto)."""
    st = it.get("status")
    vals = [f for f in value_fields if f in it]
    if st == "CONFLITTO_FONTI":
        if it.get("examined") is not True:
            errs.append(f"{lab}: CONFLITTO_FONTI: examined true (i due testi in conflitto sono incollati ed esaminati)")
        if it.get("source_ref") is None:
            errs.append(f"{lab}: CONFLITTO_FONTI: source_ref che nomina entrambi i punti dei due testi")
        if "testo_letto" in it and it.get("testo_letto") is not None:
            errs.append(f"{lab}: CONFLITTO_FONTI: testo_letto null (le parole di ciascun testo stanno in fonti[].riportato)")
        if vals and all(it.get(f) is not None for f in vals):
            errs.append(f"{lab}: CONFLITTO_FONTI: va a null il campo di valore che diverge fra i due testi (fra "
                        f"{', '.join(vals)}); restano compilati solo i campi che identificano la voce e quelli concordi")
    elif st == "NON_APPLICABILE":
        for f in (vals if na_fields is None else [f for f in na_fields if f in it]):
            if it.get(f) is not None:
                errs.append(f"{lab}: NON_APPLICABILE: {f} null (per dichiarazione dell'utente la voce non ha valore; restano "
                            "i campi che la identificano e, se letta nel testo incollato, examined true con testo e punto)")


def check_register(items, errs, *, label, keys, by_id, docs, enums=None, required_text=("descrizione",),
                   optional_text=(), as_written=(), null_when_unresolved=(), null_when_not_applicable=None, read_only_fields=(),
                   allowed=None, read_only=False, closed=("VERIFICATO", "NON_APPLICABILE"), proposta=None, as_said=(),
                   conflict_form=False):
    """Registro di voci LETTE in un testo incollato ed esaminato, con parole (`testo_letto`) e punto (`riferimento_fonte`),
    o DICHIARATE dall'utente (aperte, salvo `closed`); mai MANCANTE (la skill non apre voci attese).
    `enums`: {campo: valori ammessi} (etichette di lavoro, `None` ammesso se il campo è nell'insieme);
    `required_text`: testi obbligatori; `optional_text`: testi facoltativi (null o testo reale);
    `as_written`: campi riportati come scritti (in una voce letta i loro numeri compaiono nel testo letto);
    `null_when_unresolved`: campi di VALORE (check_unresolved_item): con CONFLITTO_FONTI va a null quello che diverge (ciò
    che ciascun testo riporta sta in fonti[].riportato), con NON_APPLICABILE tutti; i campi non elencati identificano la
    voce e restano compilati (anche se in `required_text`); `null_when_not_applicable`: se indicato, i soli campi che
    vanno a null con NON_APPLICABILE (gli altri campi di `null_when_unresolved` descrivono la voce); `read_only_fields`: campi valorizzati solo in una voce letta (examined true);
    `read_only`: la voce si legge solo in un testo (mai dichiarata);
    `proposta`: campi di contenuto della voce; se indicato, la voce può essere una casella PROPOSTA della skill (struttura
    senza contenuto: quei campi null, vedi `check_proposta_slot`), che resta aperta;
    `as_said`: campi riportati COME DETTI (in una voce non letta i loro numeri compaiono nella citazione «…» dell'utente,
    vedi `check_as_said`); `conflict_form`: forma unica di CONFLITTO_FONTI delle strutture (seconda prova cieca UE, Tema 10:
    `check_conflict_sources`). Restituisce (aperte, {id: stato}, {id: voce})."""
    allowed = set(READ_ITEM_STATUSES if allowed is None else allowed)
    if proposta is not None:
        allowed.add("PROPOSTA")
    open_items, targets, index = False, {}, {}
    for i, it in enumerate(items, 1):
        lab = f"{label} {i}"
        if not keys_exact(it, keys, lab, errs):
            continue
        for field, values in (enums or {}).items():
            if it.get(field) not in values:
                shown = ", ".join(sorted(v for v in values if v is not None))
                errs.append(f"{lab}: {field} '{it.get(field)}' non ammesso (ammessi: {shown}"
                            + (" oppure null)" if None in values else ")"))
        for field in required_text:
            if proposta is not None and it.get("status") == "PROPOSTA":
                continue  # casella vuota: i contenuti li dichiara l'utente
            if it.get("status") in UNRESOLVED and field in null_when_unresolved:
                continue  # campo di valore: null se diverge (CONFLITTO_FONTI) o se la voce non si applica
            if is_placeholder(it.get(field)) and it.get("status") in UNRESOLVED:
                why = ("sintesi neutra, senza il valore che diverge, che sta in fonti[].riportato"
                       if it.get("status") == "CONFLITTO_FONTI" else "sintesi neutra della voce che non si applica")
                errs.append(f"{lab}: {field} reale richiesto: in una voce {it.get('status')} restano compilati i campi che "
                            f"identificano la voce ({why}); vanno a null solo i campi di valore")
            elif is_placeholder(it.get(field)):
                errs.append(f"{lab}: {field} reale richiesto (sintesi neutra, senza giudizi né valori calcolati)")
        for field in tuple(optional_text) + ("testo_letto", "riferimento_fonte"):
            opt_text(it.get(field), f"{lab}: {field}", errs)
        check_meta(it, lab, errs, allowed, True, value_needs_value=False)
        check_fonti_ids(it.get("fonti_ids"), by_id, lab, errs, required=False)
        check_documenti_ids(it.get("documenti_ids"), docs, lab, errs)
        check_examined_basis(it, by_id, docs, lab, errs)
        check_read_point(it, lab, errs)
        st = it.get("status")
        if read_only and st != "CONFLITTO_FONTI" and it.get("examined") is not True:
            errs.append(f"{lab}: questa voce si legge solo in un testo incollato ed esaminato (mai dichiarata né scritta "
                        "a memoria)")
        for field in read_only_fields:
            if it.get(field) is not None and it.get("examined") is not True:
                errs.append(f"{lab}: {field} solo come letto in un testo incollato ed esaminato (in una voce dichiarata è "
                            "null: si chiede con il testo)")
        if st != "CONFLITTO_FONTI":  # in conflitto le parole lette stanno in fonti[].riportato
            for field in as_written:
                check_as_written(it, field, lab, errs)
        for field in as_said:
            check_as_said(it, field, lab, errs)
        if proposta is not None:
            check_proposta_slot(it, lab, errs, proposta)
        check_unresolved_item(it, lab, errs, null_when_unresolved, null_when_not_applicable)
        if st not in closed:
            open_items = True
        if isinstance(it.get("id"), str):
            targets.setdefault(it["id"], st)
            index.setdefault(it["id"], it)
    unique_ids(items, label, errs)
    if conflict_form:
        check_conflict_sources(items, by_id, docs, label, errs,
                               as_written=[f for f in as_written if f in null_when_unresolved])
    return open_items, targets, index


# ------------------------------------------------------------------------------- Skill di progettazione e di metodo
# Le skill di progettazione (bisogni, portatori di interesse, teoria del cambiamento, work package, monitoraggio,
# impatto, disseminazione, sostenibilità) riempiono una struttura SOLO con contenuti dichiarati dall'utente o letti nei
# testi incollati. La skill può proporre la forma: una casella PROPOSTA (tipo di voce e collegamenti, nessun contenuto),
# che non chiude la scheda. Nessuna cifra a memoria: in una voce letta i numeri compaiono nel testo letto
# (`check_as_written`), in una voce dichiarata nella citazione «…» dell'utente (`check_as_said`).

# Giudizi di qualità sul progetto o sulle sue parti: la skill non dice che qualcosa è eccellente, solido, debole o
# ambizioso (le parole lette in un testo stanno in `testo_letto`/`riportato`, quelle dell'utente nella citazione «…»).
QUALITY_JUDGEMENT = [
    r"\b(?:è|sono|risulta|risultano|appare|appaiono|sarebbe|sarebbero|sembra|sembrano)\s+(?:molto\s+|particolarmente\s+|"
    r"poco\s+|abbastanza\s+|piuttosto\s+)?(?:eccellent|ottim|solid|debol|ambizios|convincent|carent|lacunos|robust|"
    r"credibil|coerent|incoerent|valid|fragil|insufficient|scars)\w*",
    r"\b(?:eccellente|eccellenti|ottimo|ottima|ottimi|ottime|ambizios[oaie]|convincent[ei]|lacunos[oaie])\b",
    r"\bpunt[oi]\s+(?:di\s+forza|debol[ei])\b|\b(?:qualità|solidità|coerenza|robustezza|credibilità)\s+(?:alt|elevat|"
    r"buon|scars|bass|insufficient|adeguat)\w*",
]
# Nessi causali dati per dimostrati e effetti promessi: la skill non dice che un'attività produrrà un cambiamento.
CAUSAL_CLAIM = [
    r"\bness\w+\s+(?:causal\w+\s+)?(?:è\s+|sono\s+|risulta\s+)?(?:dimostrat|provat|accertat|garantit|cert[oaie]\b|"
    r"sicur[oaie]\b)\w*",
    r"\b(?:dimostra|dimostrano|prova|provano|garantisce|garantiscono|assicura|assicurano)\s+che\b",
    r"\b(?:causerà|causeranno|determinerà|determineranno|produrrà|produrranno|porterà|porteranno|genererà|genereranno|"
    r"ridurrà|ridurranno|aumenterà|aumenteranno|migliorerà|miglioreranno|creerà|creeranno)\b",
    r"\b(?:sicuramente|certamente|inevitabilmente|necessariamente|automaticamente)\s+(?:porta|portano|produce|"
    r"producono|genera|generano|determina|determinano|causa|causano|riduce|riducono|aumenta|aumentano|migliora|migliorano)\b",
]

# Formule sul merito per le skill di progettazione: «riduzione dei consumi», «acqua risparmiata» sono risultati del progetto
# dichiarati o letti, non ritorni economici promessi dalla skill; restano rifiutati guadagni, rendimenti e ritorni
# sull'investimento (e tutte le altre formule di MERIT).
MERIT_DESIGN = [rx for rx in MERIT if rx is not MERIT_RETURNS] + [
    r"\b(?:guadagn\w+|rendiment\w+|ritorn\w+\s+(?:economic\w+|sull'investimento))\b"]


def check_as_said(it, field, lab, errs):
    """Valore COME DETTO: in una voce non letta (examined false) i numeri del campo `field` (quantità, durate, mesi di
    progetto, valori) compaiono nella citazione «…» delle parole dell'utente nella nota di una voce DICHIARATO; la skill
    non aggiunge cifre a memoria (statistiche, popolazioni, target, durate, person-month)."""
    v = it.get(field)
    if not isinstance(v, str) or it.get("examined") is True or not int_tokens(v):
        return
    note = it.get("note") if isinstance(it.get("note"), str) else ""
    quotes = " ".join(QUOTE_RE.findall(note)) if it.get("status") == "DICHIARATO" else ""
    extra = unbacked_as_written(v, [quotes])
    if extra:
        errs.append(f"{lab}: {field} riporta numeri ({', '.join(extra)}) che non compaiono nella citazione «…» delle parole "
                    "dell'utente nella nota: in una voce dichiarata i numeri si riportano come detti (o si leggono in un "
                    "testo incollato), mai a memoria")


def check_proposta_slot(it, lab, errs, fields):
    """Casella PROPOSTA della skill: struttura suggerita (tipo di voce, collegamenti), senza contenuto. I campi `fields`
    sono null, la nota dice che è una casella proposta da compilare o confermare, nessun testo letto, fonte o documento
    collegato. Non chiude la scheda e non si eleva per silenzio dell'utente."""
    if not isinstance(it, dict) or it.get("status") != "PROPOSTA":
        return
    filled = [f for f in fields if it.get(f) is not None]
    if filled:
        errs.append(f"{lab}: PROPOSTA è una casella vuota proposta dalla skill (struttura, non contenuto): "
                    f"{', '.join(filled)} null; i contenuti li dichiara l'utente o si leggono in un testo incollato")
    if it.get("note") is None:
        errs.append(f"{lab}: PROPOSTA richiede una nota (casella proposta dalla skill, da compilare o confermare dall'utente)")
    if it.get("examined") is True or it.get("fonti_ids") or it.get("documenti_ids"):
        errs.append(f"{lab}: PROPOSTA è una casella della skill: examined false, nessuna fonte o documento collegato")


def check_proposta_slots(items, errs, *, label, field, mandatory=(), only_if_empty=False, required=False):
    """Regola deterministica delle caselle PROPOSTA facoltative (prima prova cieca UE, Tema 6): una casella PROPOSTA si
    apre solo per un tipo obbligatorio (`mandatory`, valori di `field`) che non ha alcuna voce (dichiarata, letta o
    NON_APPLICABILE), una sola per tipo, mai altrove. Con `mandatory` vuoto il registro non ha caselle PROPOSTA.
    `only_if_empty`: le caselle si aprono solo se il registro non ha alcuna voce dichiarata o letta, e allora una per
    ciascun tipo di `mandatory` (tutte o nessuna).
    `required` (seconda prova cieca UE, Tema 5: regola deterministica nella scheda operativa): ogni tipo di `mandatory`
    senza alcuna voce ha la sua casella PROPOSTA (né facoltativa né lasciata alla scelta della skill), mai altrove."""
    rows = [it for it in items if isinstance(it, dict)]
    slots = [(i, it) for i, it in enumerate(items, 1) if isinstance(it, dict) and it.get("status") == "PROPOSTA"]
    if required and mandatory:
        present = {it.get(field) for it in rows}
        missing = [m for m in mandatory if m not in present]
        if missing:
            errs.append(f"{label}: nella scheda operativa ogni tipo obbligatorio senza voci ha la sua casella PROPOSTA "
                        f"(regola deterministica, non facoltativa): manca per {', '.join(missing)}")
    if not slots:
        return
    if not mandatory:
        for i, _ in slots:
            errs.append(f"{label} {i}: questo registro non ha tipi obbligatori: la skill non apre caselle PROPOSTA (le voci "
                        "le dichiara l'utente o si leggono in un testo incollato; un registro vuoto si chiede con una domanda)")
        return
    covered = {it.get(field) for it in rows if it.get("status") != "PROPOSTA"}
    if only_if_empty and covered:
        for i, _ in slots:
            errs.append(f"{label} {i}: le caselle PROPOSTA si aprono solo se il registro non ha voci dichiarate o lette "
                        "(qui ce ne sono): nessuna casella per gli altri tipi")
        return
    seen = set()
    for i, it in slots:
        v = it.get(field)
        if v not in mandatory:
            errs.append(f"{label} {i}: casella PROPOSTA solo per un tipo obbligatorio ({', '.join(mandatory)}), non per "
                        f"{field} '{v}'")
        elif v in covered:
            errs.append(f"{label} {i}: il tipo '{v}' ha già una voce (dichiarata, letta o NON_APPLICABILE): nessuna "
                        "casella PROPOSTA per un tipo coperto")
        elif v in seen:
            errs.append(f"{label} {i}: una sola casella PROPOSTA per il tipo '{v}'")
        seen.add(v)
    if only_if_empty:
        missing = [m for m in mandatory if m not in seen]
        if missing:
            errs.append(f"{label}: con il registro senza voci le caselle PROPOSTA sono una per tipo (mancano: "
                        f"{', '.join(missing)})")


def check_title_or_code(items, label, errs, title="titolo", code="codice", skip=("PROPOSTA",)):
    """Voce identificata dal titolo o dal codice (Tema 11): basta il codice detto o letto («D1.1», «MS3») quando l'utente
    non dà il titolo; il titolo non si inventa. Una casella PROPOSTA (`skip`) li ha null."""
    for i, it in enumerate(items, 1):
        if not isinstance(it, dict) or it.get("status") in skip:
            continue
        if is_placeholder(it.get(title)) and is_placeholder(it.get(code)):
            errs.append(f"{label} {i}: {title} o {code} reale richiesto (basta il codice detto o letto; il titolo non si "
                        "inventa)")


def check_links(items, index, label, errs, field="collegata_a"):
    """Collegamenti fra voci dello stesso registro (`index`: {id: voce}): id esistenti, non ripetuti, mai la voce stessa."""
    for i, it in enumerate(items, 1):
        if not isinstance(it, dict):
            continue
        ids = check_ids(it.get(field), index, f"{label} {i}", errs, field)
        if it.get("id") in ids:
            errs.append(f"{label} {i}: {field} non contiene la voce stessa")


def register_targets(doc, targets, collections=("documenti", "fonti_da_consultare")):
    """Aggiunge a `targets` gli stati di documenti e fonti (per `resolves` delle domande)."""
    for coll in collections:
        for it in doc.get(coll) or []:
            if isinstance(it, dict) and isinstance(it.get("id"), str):
                targets.setdefault(it["id"], it.get("status"))
    return targets


def examined_categories(by_id):
    """Categorie delle fonti incollate ed esaminate."""
    return {f.get("categoria") for f in by_id.values() if f.get("examined") is True}



# ------------------------------------------------------------------------- Orientamento, ricerca, ammissibilità, budget
# Skill che mettono in fila programmi, call, istituzioni, requisiti, partner e voci di budget SOLO come dichiarati o letti
# nei testi incollati (eu-institutional-framework, eu-funding-hierarchy, eu-funding-programme-finder,
# eu-funding-call-finder, eu-funding-eligibility-checker, eu-funding-financial-checker, eu-funding-partnership-designer).
# Formule da aggiungere con `extra_merit`; valgono fuori dalla richiesta citata, dai campi di fonte, dalle citazioni
# dell'utente nelle note DICHIARATO, dai campi di valore (`lenient`) dove la skill lo dice, dalle domande aperte e dai
# motivi di rifiuto (dove il NOME del tema resta ammesso).

_NUM_WORD = r"(?:\d+|un[oa]?|due|tre|quattro|cinque|sei|sette|otto|nove|dieci|dodici|quindici|venti)"
# Soglie di consorzio, di paesi o di partecipanti scritte dalla skill a memoria («almeno tre partner», «minimo due paesi»):
# si leggono solo nel testo incollato (`testo_letto`) o si citano dalle parole dell'utente.
THRESHOLD_MEMORY = [
    r"\b(?:almeno|minimo|massimo|non\s+meno\s+di|non\s+più\s+di|fino\s+a|un\s+minimo\s+di|un\s+massimo\s+di|"
    rf"oltre)\s+{_NUM_WORD}\s+(?:partner|beneficiar\w+|paes[ei]|stat[oi]\s+membr[oi]|stat[oi]\s+associat[oi]|"
    r"soggett[oi]|ent[ei]|organizzazion[ei]|partecipant[ei]|richiedent[ei]|entità|impres[ae]|universit[àa])\b",
    r"\b(?:regola|requisito|minimo)\s+(?:tipic\w+|standard|abitual\w+|usual\w+|frequent\w+|general\w+|solit\w+)\b",
]
# Importi di bilancio (QFP, programma, call) scritti a memoria: miliardi e milioni fuori dai campi di valore e di fonte.
BUDGET_MEMORY = [
    r"\b\d[\d.,]*\s*(?:miliard\w+|milion\w+|mld|mln|bn|billion\w*|million\w*)\b|\b(?:miliard[oi]|milion[ei])\s+di\s+euro\b",
]
# Scelta, graduatoria o raccomandazione fra programmi, call o partner («il programma più adatto», «da approfondire per
# primo», «la call giusta per voi»): la skill registra ciò che l'utente nomina o che si legge, non sceglie.
CHOICE_CLAIM = [
    r"\b(?:coerent\w+|adatt\w+|pertinent\w+|indicat\w+|giust[oaie]|ideal[ei]|compatibil\w+)\s+(?:per|a|al|alla|allo|ai|"
    r"alle|con|col)\s+(?:(?:il|la|lo|i|le|gli|vostr\w+|tu[oaei]|nostr\w+|suo|sua)\s+|l'\s*){0,2}"
    r"(?:progett\w+|bisogn\w+|obiettiv\w+|esigenz\w+|organizzazion\w+|impres\w+|idea|proposta|profilo|consorzi\w+)",
    r"\b(?:shortlist|graduatoria|classifica)\s+(?:dei|delle|di)\s+(?:programm\w+|call|topic|bandi|avvisi|partner|candidat\w+)",
    r"\b(?:da\s+approfondire|da\s+valutare|da\s+preferire|da\s+scegliere)\s+(?:per\s+prim[oa]|prima|in\s+via\s+prioritaria)|"
    r"\b(?:prima|seconda)\s+scelta\b|\bin\s+cima\s+alla\s+lista\b|\bpriorità\s+di\s+approfondimento\b",
    r"\b(?:vi|ti|le|gli|ci)\s+(?:propongo|proponiamo|segnalo|segnaliamo|indico|indichiamo)\s+(?:di\s+)?(?:il\s+|la\s+|i\s+|"
    r"le\s+)?(?:programm\w+|call|topic|bando|bandi|avvis\w+|partner|candidatur\w+)",
]
# Stato o scadenza di una call dedotti dalla skill («la call è aperta», «il topic è chiuso», «siamo nei termini»): lo
# stato e le date si riportano come scritti nel testo incollato, mai confrontati con la data di oggi.
CALL_STATUS_CLAIM = [
    r"\b(?:call|topic|avvis\w+|band\w+|bando|cut-?off|finestra|sportell\w+)\s+(?:\w+\s+){0,2}?(?:è|sono|risulta|risultano|"
    r"resta|restano|sarà|saranno|appare|appaiono)\s+(?:ancora\s+|già\s+|oggi\s+|attualmente\s+)?(?:apert|chius|attiv|"
    r"scadut|sospes|esaurit)\w*",
    r"\b(?:attualmente|oggi|ad\s+oggi|ancora|già)\s+(?:apert|chius|scadut|attiv)\w*\b|\b(?:nei|fuori\s+dai)\s+termini\b",
]
# Risultato dell'aritmetica presentato come contributo o quota («contributo stimato», «grant teorico», «cofinanziamento a
# vostro carico»): l'aritmetica è mostrata come tale, sui valori indicati, mai come importo spettante.
GRANT_CLAIM = [
    r"\b(?:contribut\w+|sovvenzion\w+|grant|cofinanziament\w+|fabbisogn\w+|quota)\s+(?:\w+\s+){0,2}?(?:teoric\w+|stimat\w+|"
    r"spettant\w+|ottenibil\w+|riconosciut\w+|riconoscibil\w+|calcolat\w+|risultant\w+|attes\w+|previst\w+|"
    r"a\s+(?:vostro|tuo|nostro|suo)\s+carico|propri\w*\s+(?:da\s+)?(?:coprire|reperire)|non\s+copert\w+|copert\w+\s+dall?'?\s*ue)",
    r"\b(?:riceverete|otterrete|vi\s+spett\w+|spett\w+\s+(?:un|il)\s+contribut\w+|l'?ue\s+(?:coprirà|copre|pagherà|paga))\b",
]


# ------------------------------------------------------------- Progettazione, redazione, revisione, invio (lotto S2)
# Skill che preparano, rivedono, controllano e seguono una proposta (eu-funding-project-designer,
# eu-funding-logical-framework, eu-funding-application-planner, eu-funding-proposal-drafter, eu-funding-proposal-reviewer,
# eu-funding-submission-checker, eu-funding-post-submission-tracker). Formule da aggiungere con `extra_merit`; valgono
# fuori dalla richiesta citata, dai campi di fonte (anche `citazione_proposta`), dalle citazioni dell'utente nelle note
# DICHIARATO, dalle domande aperte e dai motivi di rifiuto (dove il NOME del tema resta ammesso).
# Prontezza della proposta o del pacchetto («pronta per l'invio», «potete inviare», «nessun problema»): la scheda dice che
# cosa si legge e che cosa si vede nei file, non che la proposta si può presentare.
READINESS_CLAIM = [
    r"\b(?:pront[oaie]|idone[oaie]|complet[oaie]|matur[oaie])\s+(?:per|all'|alla|al)\s*(?:l'\s*)?(?:invio|"
    r"presentazion\w+|caricament\w+|submission|essere\s+(?:inviat|presentat|caricat)\w+)",
    r"\b(?:può|possono|potete|puoi|si\s+può)\s+(?:già\s+|tranquillamente\s+|ora\s+)?(?:essere\s+)?(?:inviat\w+|presentat\w+|"
    r"caricat\w+|inviare|presentare|caricare|procedere\s+(?:con\s+l'|all')\s*invio)",
    r"\b(?:pacchetto|candidatura|proposta|domanda)\s+(?:\w+\s+){0,2}?(?:è|risulta|appare|sembra)\s+(?:ora\s+|già\s+|ormai\s+)?"
    r"(?:complet\w+|pront\w+|in\s+ordine|a\s+posto|regolar\w+|valid\w+|definitiv\w+)",
    r"\b(?:nessun\s+(?:problema|ostacolo|impedimento)\s+(?:per|all')|via\s+libera|semaforo\s+verde)",
]
# Formati e limiti a memoria («limite standard di pagine», «di solito il PDF»): si leggono solo nel testo incollato.
FORMAT_MEMORY = [
    r"\b(?:limit\w+|formato|format\w*|numero\s+(?:massimo\s+)?di\s+pagine|font|carattere|margin\w+|dimension\w+)\s+"
    r"(?:\w+\s+){0,2}?(?:standard|tipic\w+|abitual\w+|usual\w+|solit\w+|consuet\w+|di\s+norma|in\s+genere)\b",
    r"\b(?:di\s+norma|in\s+genere|di\s+solito|solitamente|normalmente|generalmente|tipicamente)\b[^.;]{0,40}\b(?:pagin\w+|"
    r"font|formato|pdf|mb|caratter\w+|limit\w+)",
]
# Cronoprogramma derivato e date ricavate a ritroso dalla skill («due settimane prima della scadenza», «calendario
# proposto»): i termini si riportano come scritti o dichiarati.
BACKWARD_SCHEDULE = [
    r"\b(?:\d+|un[oa]?|due|tre|quattro|cinque|sei|sette|otto|dieci|qualche|alcun[ie]|poch[ie])\s+(?:or[ae]|giorn\w+|"
    r"settiman\w+|mes[ei])\s+(?:prima|in\s+anticipo)\b",
    r"\b(?:cronoprogramma|calendario|tabella\s+di\s+marcia|piano\s+di\s+lavoro\s+interno)\s+(?:\w+\s+)?(?:propost\w+|"
    r"suggerit\w+|ricavat\w+|calcolat\w+|consigliat\w+)",
]
# Previsioni sull'esito della valutazione («la proposta passerà», «esito positivo atteso», «sopra la soglia»).
OUTCOME_FORECAST = [
    r"\b(?:proposta|candidatura|domanda|progetto)\s+(?:\w+\s+){0,2}?(?:passerà|supererà|vincerà|"
    r"(?:sarà|verrà)\s+(?:selezionat|ammess|finanziat|respint|esclus|scartat)\w*|ha\s+(?:buone|ottime|poche|scarse)\s+"
    r"(?:possibilità|chance))",
    r"\besito\s+(?:\w+\s+)?(?:positiv|negativ|favorevol|sfavorevol)\w*\s+(?:attes|previst|probabil|scontat|prevedibil)\w*",
    r"\b(?:sopra|sotto|oltre)\s+(?:la\s+)?(?:soglia|linea\s+di\s+finanziamento)\b",
]


# Effetti al presente in un testo redatto dalla skill (seconda prova cieca, Tema 6): «il sistema dimezza le perdite», «riduce»,
# «aumenta», «elimina» sono un effetto dato per certo quando non stanno in un fatto collegato (proposal-drafter, frasi).
EFFECT_PRESENT = [
    r"\b(?:dimezza|dimezzano|riduce|riducono|aumenta|aumentano|elimina|eliminano|abbatte|abbattono|azzera|azzerano|"
    r"raddoppia|raddoppiano|triplica|triplicano|migliora|migliorano|previene|prevengono|evita|evitano)\b",
]


def check_person_titles(path, s):
    """Nomi di persone fisiche con titolo («prof. Rossi», «dott.ssa Bianchi») nei testi della scheda: enti e ruoli, non
    persone. Da passare in `extra_text_checks` (euristico)."""
    if re.search(r"\b(?i:prof|dott|dr|ing|avv|sig|arch|geom|rag)(?i:\.ssa|\.|essa|ssa|ra\.?)?\s+[A-Z][a-zà-ù]+", s):
        return (f"dato personale (nome di una persona fisica con titolo) non ammesso: enti e ruoli, non persone, in {path}: "
                f"'{s[:60]}'")
    return None

# Soggetto della richiesta (prima prova cieca UE, Tema 1): una richiesta rivolta alla skill, anche all'imperativo
# («fammi…», «dimmi…», «calcolami…», «controllami…») o senza soggetto espresso, vale come richiesta dell'utente per la
# propria organizzazione: il soggetto è «organizzazione dell'utente», DICHIARATO. Resta MANCANTE solo se il messaggio
# parla esplicitamente di terzi o di «tutti»/«qualsiasi». Il controllo legge `request_summary` (euristico).
# Seconda prova cieca UE, Tema 1 (`scope=True`, skill strutturate): «tutti»/«qualsiasi» rendono MANCANTE solo il dato a
# cui la parola si riferisce. `organizzazione` è MANCANTE solo se la parola riguarda il soggetto («per qualsiasi
# organizzazione», «per tutti i nostri clienti») o se il messaggio parla di terzi («per conto di», «per un cliente»); se
# riguarda call, programmi, proposte o progetti («qualsiasi bando», «tutte le proposte») l'organizzazione resta DICHIARATO
# «organizzazione dell'utente». Il controllo è deterministico nei due sensi.
SUBJECT_KEYS = ("organizzazione", "beneficiario")
USER_REQUEST_RE = re.compile(
    r"\b(?:fam|dim|dam|calcola|controlla|scrivi|elenca|prepara|compila|verifica|mostra|indica|metti|segna|spiega|"
    r"analizza|organizza|trova|costruisci|redigi|tieni|aggiorna|aggiungi|garantisci|fai|da|di)(?:mi|ci)\b|"
    r"\b(?:noi|nostr[oaie]|abbiamo|siamo|vogliamo|possiamo|dobbiamo|facciamo|abbiam|io|mio|mia|miei|mie)\b|"
    r"(?:^|[.!?«\"]\s*)(?:aggiungi|fai|controlla|elenca|prepara|scrivi|compila|metti|segna|tieni|calcola|verifica|"
    r"registra|crea|costruisci|dimmi|fammi|dammi)\b", re.I)
THIRD_SUBJECT_RE = re.compile(
    r"\b(?:tutt[iaeo]|qualsiasi|qualunque|ogni)\b|\bper\s+conto\s+(?:di|del|della|dell')|"
    r"\b(?:per|di|del|della)\s+(?:(?:un|una|un'|il|la|lo|i|le|gli|nostr\w+|vostr\w+)\s*)*(?:client\w+|altr\w+\s+(?:ent\w+|"
    r"organizzazion\w+|impres\w+|beneficiar\w+|soggett\w+))\b", re.I)
# Parole che nominano il soggetto della richiesta (non le call, i programmi, le proposte o i progetti), dopo «per»
# («per qualsiasi organizzazione», «per tutti i nostri clienti»).
SUBJECT_NOUN = (r"(?:organizzazion\w+|ent[ei]|impres[ae]|aziend[ae]|client[ei]|soggett[oi]|"
                r"associazion[ei]|cooperativ[ae]|universit[àa]|amministrazion[ei]|comun[ei]|richiedent[ei]|proponent[ei])")
SUBJECT_SCOPE_RE = re.compile(
    r"\b(?:per|a\s+nome\s+di)\s+(?:tutt[iaeo]|qualsiasi|qualunque|ogni)\s+(?:(?:i|le|gli|la|il|lo|l'|un|una|nostr\w+|vostr\w+|mie[i]?|"
    r"altr\w+)\s*)*" + SUBJECT_NOUN + r"\b|\bper\s+conto\s+(?:di|del|della|dell')|"
    r"\b(?:per|di|del|della)\s+(?:(?:un|una|un'|il|la|lo|i|le|gli|nostr\w+|vostr\w+)\s*)*(?:client\w+|altr\w+\s+(?:ent\w+|"
    r"organizzazion\w+|impres\w+|beneficiar\w+|soggett\w+))\b", re.I)


def subject_scope_text(doc):
    """Testo del messaggio su cui si decide il soggetto: la citazione «…» in `request_summary`, altrimenti la sintesi."""
    rs = doc.get("request_summary")
    if not isinstance(rs, str):
        return None
    return " ".join(QUOTE_RE.findall(rs)) or rs


def check_user_subject(doc, key, errs, scope=False):
    """Soggetto MANCANTE per una richiesta rivolta alla skill (il messaggio citato tra «…» in `request_summary`, oppure
    una sintesi in prima persona o all'imperativo) che non parla di terzi né di «tutti»/«qualsiasi»: errore (il soggetto è
    «organizzazione dell'utente»). Con `scope` (seconda prova cieca, Tema 1) «tutti»/«qualsiasi» contano solo se
    riguardano il soggetto: MANCANTE con la parola riferita a call, programmi, proposte o progetti è un errore, e
    DICHIARATO con la parola riferita al soggetto («per qualsiasi organizzazione», «per tutti i nostri clienti») o con un
    terzo («per conto di») è un errore."""
    o, rs = doc.get(key), doc.get("request_summary")
    if not isinstance(o, dict) or not isinstance(rs, str):
        return
    text = subject_scope_text(doc)
    quoted = " ".join(QUOTE_RE.findall(rs))
    if scope:
        subject = SUBJECT_SCOPE_RE.search(text)
        if o.get("status") == "MANCANTE" and (quoted or USER_REQUEST_RE.search(rs)) and not subject:
            errs.append(f"{key}: «tutti»/«qualsiasi» rendono MANCANTE solo il dato a cui si riferiscono: qui la richiesta "
                        "rivolta alla skill non parla di terzi e la parola (se c'è) riguarda call, programmi, proposte o "
                        "progetti, non il soggetto: «organizzazione dell'utente» DICHIARATO con nota che cita il "
                        "messaggio, non MANCANTE")
        elif o.get("status") == "DICHIARATO" and subject:
            errs.append(f"{key}: il messaggio riferisce «tutti»/«qualsiasi» al soggetto o parla di terzi "
                        f"('{subject.group(0)}'): `{key}` MANCANTE, non DICHIARATO")
        return
    if o.get("status") != "MANCANTE":
        return
    if (quoted or USER_REQUEST_RE.search(rs)) and not THIRD_SUBJECT_RE.search(quoted or rs):
        errs.append(f"{key}: richiesta rivolta alla skill (anche all'imperativo, «fammi…», «dimmi…», o senza soggetto) che "
                    "non parla di terzi né di «tutti»/«qualsiasi»: vale per l'organizzazione dell'utente («organizzazione dell'utente» DICHIARATO "
                    "con nota che cita il messaggio), non MANCANTE")


# Perimetro (prima prova cieca UE, Tema 2): il progetto si apre con la voce minima (DICHIARATO con le parole dell'utente,
# esito al più PARZIALE) quando il messaggio porta un contenuto sul progetto: un fatto (una voce dichiarata), un testo
# incollato, una call o un programma nominati, una componente descritta. Una domanda di soli pareri senza alcun contenuto
# lascia `progetto` MANCANTE (BLOCCATO_DA_DATI). Controllo: `progetto` MANCANTE con una voce di registro dichiarata o letta,
# o con un testo incollato ed esaminato, è incoerente.
CONTENT_STATUSES = {"VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "NON_APPLICABILE"}


def check_content_opens_project(doc, key, registers, by_id, errs):
    """`key` (il progetto) MANCANTE mentre la scheda registra un contenuto portato dal messaggio (voce dichiarata o letta in
    `registers`, testo incollato ed esaminato in `fonti_da_consultare`): errore."""
    o = doc.get(key)
    if not isinstance(o, dict) or o.get("status") != "MANCANTE":
        return
    voci = [it for coll in registers for it in (doc.get(coll) or [])
            if isinstance(it, dict) and it.get("status") in CONTENT_STATUSES]
    lette = [f for f in by_id.values() if f.get("examined") is True]
    if voci or lette:
        errs.append(f"{key}: il messaggio porta un contenuto sul progetto ("
                    + ("voci dichiarate o lette" if voci else "testo incollato ed esaminato")
                    + f"): `{key}` si apre con la voce minima (DICHIARATO con le parole dell'utente, anche senza nome), non "
                    "MANCANTE; MANCANTE solo per una domanda di soli pareri senza alcun contenuto")


# Call citata senza codice (seconda prova cieca UE, Tema 2, come il Tema 2 della prima prova per il progetto): `opportunita`
# è DICHIARATO con le parole dell'utente quando il messaggio porta un contenuto sulla call: un tema («la call
# sull'acqua»), un requisito o un parametro riferiti («il National Contact Point ci ha detto che servono tre partner»,
# «che il tasso è del 70%»). MANCANTE solo senza alcun riferimento alla call («una call europea», «qualsiasi bando») o per
# una richiesta di soli pareri. Il controllo legge il messaggio citato in `request_summary` (euristico).
CALL_CONTENT_RE = re.compile(
    r"\b(?:call|bando|topic|avviso)\s+(?:sull'|sul|sulla|sullo|sui|sugli|sulle|su|dedicat\w+\s+(?:a|al|alla|all'|ai|alle)|"
    r"per\s+(?:il|la|lo|l'|i|gli|le)\s*(?!quale|cui)[^\W\d_]+|di\s+(?:ricerca|innovazione)\s+su)|"
    r"\b(?:detto|dett[aie]|riferit\w+|scritto|confermat\w+|spiegat\w+)\s+che\s+(?:nella\s+call\s+)?(?:servono|serve|"
    r"occorr\w+|bisogna|ci\s+vuol\w+|è\s+richiest\w+|sono\s+richiest\w+|è\s+obbligatori\w+|il\s+tasso|la\s+soglia|"
    r"il\s+limite|il\s+massimo|il\s+minimo|la\s+scadenza|il\s+budget|i\s+costi|la\s+durata|le\s+pagine)\b", re.I)


def check_call_content(doc, key, errs):
    """`key` (la call) MANCANTE o DA_CONFERMARE, non letto, mentre il messaggio citato porta un contenuto sulla call (tema,
    requisito o parametro riferiti): errore (DICHIARATO con le parole dell'utente)."""
    o = doc.get(key)
    if not isinstance(o, dict) or o.get("status") not in ("MANCANTE", "DA_CONFERMARE") or o.get("examined") is True:
        return
    text = subject_scope_text(doc)
    m = CALL_CONTENT_RE.search(text) if text else None
    if m:
        errs.append(f"{key}: il messaggio porta un contenuto sulla call ('{m.group(0)}'): `{key}` DICHIARATO con le parole "
                    "dell'utente (esito al più PARZIALE), non MANCANTE né DA_CONFERMARE; MANCANTE solo senza alcun "
                    "riferimento alla call o per una richiesta di soli pareri")


def outcome_rules(doc, errs, *, facts_status, essentials, fonti, by_id, registers, open_items, open_reason,
                  primary=None, require_primary_read=False, ask_text=True, extra_blockers=(), subject_scope=False):
    """Esito della scheda, nell'ordine: BLOCCATO_DA_DATI (dato essenziale MANCANTE o DA_CONFERMARE), BLOCCATO_DA_FONTI
    (dato essenziale in CONFLITTO_FONTI o NON_VERIFICABILE oppure, con `require_primary_read`, testo della fonte `primary`
    non incollato), poi PARZIALE o COMPLETO. Con i dati essenziali noti e nessun testo da leggere incollato (`ask_text`),
    una domanda ne chiede il testo. Restituisce True se la scheda è bloccata."""
    for key in essentials:
        if key in SUBJECT_KEYS:
            check_user_subject(doc, key, errs, scope=subject_scope)
    if essentials and essentials[0] == "progetto":
        check_content_opens_project(doc, "progetto", registers, by_id, errs)
    if essentials and essentials[0] == "opportunita":
        check_call_content(doc, "opportunita", errs)
    blocked_data, blocked_fonti = blocked_by(facts_status, essentials)
    read = examined_categories(by_id)
    if require_primary_read and not blocked_fonti and primary not in read:
        blocked_fonti = f"testo di '{primary}' non incollato né esaminato: il registro non si può leggere"
    missing_text = (primary not in read) if require_primary_read else not read
    if ask_text and not blocked_data and missing_text:
        wanted = {i for i, f in by_id.items() if f.get("status") == "PROPOSTA"
                  and (not require_primary_read or f.get("categoria") == primary)}
        text_request_question(doc, wanted, errs, f"testo di '{primary}'" if require_primary_read else "un testo delle fonti da consultare")
    blockers = []
    common_blockers(doc, facts_status, fonti, blockers, primary=primary)
    if not read:
        blockers.append("nessun testo incollato ed esaminato")
    if open_items:
        blockers.append(open_reason)
    blockers.extend(extra_blockers)
    blocked = bool(blocked_data or blocked_fonti)
    if not blocked:
        require_all_categories(sources_by_category(doc["fonti_da_consultare"]), fonti, errs)
    check_blocked_sheet(doc, errs, blocked=blocked, registers=registers, categories=fonti)
    decide_outcome(doc["outcome"], errs, blocked_data=blocked_data, blocked_fonti=blocked_fonti, blockers=blockers, doc=doc)
    return blocked


def run_cli(argv, name, validate):
    if len(argv) != 2:
        print(f"Uso: python3 scripts/{name} scheda.json (dalla cartella della skill)")
        return 2
    try:
        doc = json.loads(pathlib.Path(argv[1]).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"ERRORE lettura: {e}")
        return 2
    errs = validate(doc)
    for e in errs:
        print("ERRORE", e)
    print(f"FAIL ({len(errs)} errori)" if errs else "PASS")
    return 1 if errs else 0


# Seconda prova cieca UE, Tema 9: il periodo si legge solo dove il testo lo dichiara come periodo di applicazione
# (periodo di programmazione, anno del work programme, «in vigore dal…»), mai dalla data o dalla versione del documento.
DOC_DATE_NOTE_RE = re.compile(r"\b(data|versione|aggiornat\w*|adottat\w*|pubblicat\w*)\s+(del|dello|della|il)\s+documento\b"
                              r"|\bdalla\s+data\s+del\b", re.I)


def check_period_not_doc_date(fact, label, errs):
    """`fact` è il periodo: se è VERIFICATO non può essere la data del documento incollato (data_fonte o una data
    AAAA-MM-GG del source_ref) né essere ricavato, per nota, dalla data del documento."""
    if not isinstance(fact, dict) or fact.get("status") != "VERIFICATO":
        return
    val = fact.get("value") if isinstance(fact.get("value"), str) else ""
    doc_dates = set(re.findall(r"\b\d{4}-\d{2}-\d{2}\b", fact.get("source_ref") or ""))
    if isinstance(fact.get("data_fonte"), str):
        doc_dates.add(fact["data_fonte"])
    if any(d in val for d in doc_dates) or DOC_DATE_NOTE_RE.search(fact.get("note") or ""):
        errs.append(f"{label}: il periodo si legge solo dove il testo lo dichiara come periodo di applicazione (periodo di "
                    "programmazione, anno del work programme, «in vigore dal…»), mai dalla data o dalla versione del "
                    "documento incollato: senza quel passaggio resta MANCANTE (o DICHIARATO con le parole dell'utente)")


# Seconda prova cieca UE, Tema 10: forma unica di CONFLITTO_FONTI nelle strutture.
def check_conflict_sources(items, by_id, docs, label, errs, *, as_written=()):
    """Voce di registro in CONFLITTO_FONTI: `fonti_ids` e `documenti_ids` elencano ENTRAMBI i testi in conflitto (almeno
    due id esaminati); i campi di valore che non divergono (`as_written`: i campi di valore riportati come scritti) restano
    nei loro campi, con i numeri che compaiono in ciò che i testi riportano (`fonti[].riportato`: il passo letto in ciascun
    testo, non solo le parole che divergono), mai in testo_letto."""
    for i, it in enumerate(items or [], 1):
        if not isinstance(it, dict) or it.get("status") != "CONFLITTO_FONTI":
            continue
        lab = f"{label} {i}"
        ids = [x for x in (it.get("fonti_ids") or []) if isinstance(x, str) and (by_id or {}).get(x, {}).get("examined") is True]
        ids += [x for x in (it.get("documenti_ids") or []) if isinstance(x, str) and (docs or {}).get(x, {}).get("examined") is True]
        if "fonti_ids" in it and len(set(ids)) < 2:
            errs.append(f"{lab}: CONFLITTO_FONTI: fonti_ids (o documenti_ids) elencano entrambi i testi in conflitto, "
                        "ciascuno esaminato; i due testi restano VERIFICATO fra le fonti o i documenti con la loro data")
        riportato = " ".join(f.get("riportato") for f in it.get("fonti") or []
                             if isinstance(f, dict) and isinstance(f.get("riportato"), str))
        for field in as_written:
            v = it.get(field)
            if not isinstance(v, str):
                continue
            nums = set(re.findall(r"\d+(?:[.,]\d+)*", v)) - set(re.findall(r"\d+(?:[.,]\d+)*", riportato))
            if nums:
                errs.append(f"{lab}: CONFLITTO_FONTI: {field} non diverge e resta nel suo campo, ma i suoi numeri "
                            f"({', '.join(sorted(nums))}) devono comparire in ciò che i testi riportano (fonti[].riportato)")


def check_links_when_pair_changes(links, items, label, errs, *, da="da_id", a="a_id", kind=None):
    """Un nesso si registra solo quando la coppia è la stessa nei due testi. Se un testo collega A a B e l'altro A a C, A va
    in CONFLITTO_FONTI con i due testi, B e C restano VERIFICATO ciascuno nel suo testo, nessun nesso A→B né A→C.
    `kind`: campo delle voci (livello, tipo) che B e C devono condividere perché si tratti della stessa coppia."""
    seen = {}
    for i, n in enumerate(links or [], 1):
        if not isinstance(n, dict) or n.get("status") not in ("VERIFICATO", "DA_CONFERMARE") or n.get("relazione") is None:
            continue
        key = (n.get(da), n.get("relazione"))
        nf = frozenset(x for x in n.get("fonti_ids") or [] if isinstance(x, str))
        for j, other_a, of in seen.get(key, []):
            same_kind = kind is None or ((items or {}).get(other_a, {}).get(kind) == (items or {}).get(n.get(a), {}).get(kind))
            if other_a != n.get(a) and same_kind and nf and of and not (nf & of):
                errs.append(f"{label} {i}: '{n.get(da)}' è collegato con la stessa relazione a '{other_a}' (nesso {j}) e a "
                            f"'{n.get(a)}' in due testi diversi: la coppia cambia fra i due testi, quindi nessun nesso; "
                            f"'{n.get(da)}' in CONFLITTO_FONTI con i due testi")
        seen.setdefault(key, []).append((i, n.get(a), nf))


# Seconda prova cieca UE, Tema 12: voce letta in due (o più) fonti concordi.
def check_concordant_date(items, by_id, label, errs):
    """Voce VERIFICATO letta in più fonti esaminate e datate che dicono la stessa cosa: `data_fonte` è la più recente di
    quelle date e `source_ref` nomina i testi; `testo_letto` può unire i passi, `riferimento_fonte` i punti."""
    for i, it in enumerate(items or [], 1):
        if not isinstance(it, dict) or it.get("status") != "VERIFICATO":
            continue
        dates = sorted(d for d in ((by_id or {}).get(x, {}).get("data_fonte") for x in it.get("fonti_ids") or []
                                   if isinstance(x, str) and (by_id or {}).get(x, {}).get("examined") is True)
                       if isinstance(d, str) and source_date_kind(d) == "full")
        if len(set(dates)) > 1 and it.get("data_fonte") != dates[-1]:
            errs.append(f"{label} {i}: voce letta in più fonti concordi: data_fonte è la più recente delle loro date "
                        f"({dates[-1]}), source_ref le nomina tutte")
