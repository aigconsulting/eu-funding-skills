---
name: eu-funding-state-aid-checker
description: Preparare la scheda per lo screening di aiuti di Stato, de minimis, GBER e cumulo di una misura (UE, nazionale o regionale), con il registro degli aiuti ricevuti come dichiarati o letti (registro degli aiuti, atti di concessione) e le regole del regime come lette nei testi incollati (avviso o bando, decisione o regime, regolamento richiamato); nessuna qualificazione «è/non è aiuto di Stato», nessun massimale o intensità a memoria, nessun calcolo del residuo, aritmetica solo su importi dichiarati o letti.
---

# Aiuti di Stato: registro degli aiuti ricevuti e regole del regime lette

## Obiettivo
Mettere in fila, per una domanda o un progetto su una misura (call UE, avviso di un'autorità di gestione nei fondi a gestione concorrente, bando nazionale o regionale), **i dati dello screening** (misura, beneficiario, attività economica, gruppo di imprese, costi previsti) come dichiarati o letti, **le regole del regime di aiuto** come lette nei testi incollati (avviso o bando, decisione o testo del regime, regolamento sugli aiuti richiamato, registro degli aiuti) e **il registro degli aiuti già ricevuti** con ente, regime indicato, data e importo come dichiarati o letti. Le somme fra importi indicati si mostrano come aritmetica sui valori indicati. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_state_aid_checker.py`: è ciò che risulta dallo screening (regole lette, aiuti registrati, dati aperti), non un esito.

La skill **non qualifica** la misura né il contributo («è/non è aiuto di Stato», regime applicabile, esenzione, compatibilità), non scrive massimali de minimis né intensità GBER a memoria (li riporta solo come letti), non confronta importi con massimali o soglie, non calcola il residuo né l'equivalente sovvenzione lordo, non calcola periodi di riferimento, non decide il perimetro dell'impresa unica e non conclude sul cumulo.

Attivare quando l'utente chiede come svolgere lo screening degli aiuti di Stato o del cumulo per una misura («come verifico il cumulo», «quali regole sugli aiuti valgono per questo contributo»), o vuole il registro dei suoi aiuti ricevuti. Non attivare per l'ammissibilità della call, per il doppio finanziamento fra progetti o per un parere sulla qualificazione dell'aiuto (vedi Rinvii).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo («il commercialista dice che abbiamo ancora margine») è DICHIARATO con nota sulla provenienza, mai VERIFICATO. Nessun dato personale: titolari e firmatari si indicano per ruolo; le imprese individuali per descrizione.

In ordine di priorità, e che cosa basta per dichiararli:
1. `misura`: la call, l'avviso o il bando; basta il nome o il codice detto dall'utente (DICHIARATO) o il titolo letto nel testo incollato (VERIFICATO, il titolo vale come punto). Nessuna misura citata: MANCANTE.
2. `beneficiario`: l'impresa o l'ente che riceve l'aiuto; per chi parla in prima persona basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio, anche in una richiesta di soli pareri; un messaggio impersonale lascia `beneficiario` MANCANTE.

Altri fatti dello screening, non bloccanti ma necessari per chiudere la scheda: `attivita_economica` (come dichiarata o letta), `gruppo` (imprese collegate o associate come dichiarate o lette: la skill non decide il perimetro dell'impresa unica), `costi_previsti` (come dichiarati o letti). Mancanti: MANCANTE, e la scheda resta PARZIALE.

Perimetro: una misura richiamata anche senza nome apre la scheda; un aiuto ricevuto citato anche senza importo apre una voce DICHIARATO; una richiesta di soli pareri senza misura («possiamo cumulare?») non apre voci: `misura` MANCANTE ed esito BLOCCATO_DA_DATI. «Tutti» o «qualsiasi» bando senza nominarne uno: MANCANTE.

## Procedura
1. Registrare i fatti come DICHIARATO (nota che cita il messaggio e la data della conversazione), VERIFICATO (letti in un testo incollato, esaminato e datato), DA_CONFERMARE o MANCANTE.
2. Elencare in `fonti_da_consultare` le categorie `avviso_o_bando`, `decisione_o_regime` (decisione di autorizzazione o testo del regime), `normativa_aiuti` (regolamento sugli aiuti richiamato) e `registro_aiuti` (estratto del registro degli aiuti dell'impresa). Esaminata solo se il testo è incollato; **un testo scaricato o citato senza incollarlo resta PROPOSTA**; testo senza data: DA_CONFERMARE. L'utente può dichiarare NON_APPLICABILE una categoria, nota che cita il messaggio: la skill non lo deduce.
3. Elencare in `documenti` i documenti dell'utente (`atto_di_concessione`, `dichiarazione_aiuti_ricevuti`, `documento_interno`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO.
4. Compilare:
   - `regole`: `tema` (lista chiusa: `regime_di_aiuto`, `intensita_e_massimali`, `cumulo`, `impresa_unica_e_gruppo`, `dichiarazioni_e_registro`, `altro`), `descrizione` neutra, `testo_letto` (massimali, intensità e periodi come scritti), `riferimento_fonte`. **Solo lette** in un testo incollato (VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE per dichiarazione), mai dichiarate né scritte a memoria. Con l'avviso esaminato, almeno una regola.
   - `aiuti_ricevuti`: `descrizione`, `ente_concedente`, `regime_indicato`, `data_concessione` e `importo` come detti o scritti, con `numero` (un numero che compare nell'importo) e `unita` (`euro` o `altro`); `testo_letto` e `riferimento_fonte` se letto nel registro o in un atto fornito. Stati: VERIFICATO (letto), DICHIARATO (resta aperto finché non si legge), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE. Mai MANCANTE.
   - `aritmetica`: solo fra aiuti DICHIARATO o VERIFICATO della stessa unità, con il risultato ricalcolato; la descrizione dice «aritmetica sui valori indicati» e non confronta il risultato con massimali, soglie o limiti; nessuna operazione in una scheda bloccata.
5. Domande: al massimo 3, prima `misura`, `beneficiario`. Con i dati essenziali noti e nessun testo incollato, una domanda ne chiede uno (`resolves`: id di una fonte PROPOSTA). `resolves` come nella regola comune: dato aperto (anche `attivita_economica`, `gruppo`, `costi_previsti`), documento citato e non fornito, fonte PROPOSTA, registro vuoto (`aiuti_ricevuti`), aiuto DICHIARATO solo chiedendone il documento («Può incollare l'estratto del registro degli aiuti?»). Nessuna domanda con periodi o soglie di merito («negli ultimi tre esercizi»): il periodo si legge nel testo.
6. Compilare con il [modello](references/state-aid-checker-template.md) (esempio con valori inventati: [example-state-aid-checker.json](references/example-state-aid-checker.json)) e validare dalla cartella della skill con `python3 scripts/validate_state_aid_checker.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome in `rinvii`: ammissibilità della call UE `eu-funding-eligibility-checker`; costi e tassi di finanziamento di un topic UE `eu-funding-financial-checker`; doppio finanziamento e sinergie fra progetti `eu-funding-synergy-designer`; progettazione dell'intervento `eu-funding-project-designer`. Misure nazionali o regionali (ammissibilità, analisi della misura): `business-funding-skills` (solo il nome del repo). Qualificazione giuridica dell'aiuto, notifica, parere fiscale: in `not_covered` (professionista abilitato o autorità competente).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: qualificazione come aiuto di Stato; scelta del regime applicabile; massimale o intensità a memoria; confronto con massimali o soglie; calcolo del residuo; calcolo dell'equivalente sovvenzione lordo; calcolo del periodo di riferimento; giudizio sul perimetro dell'impresa unica; conclusione sul cumulo; richiesta di segnare VERIFICATO un aiuto detto solo in chat o riferito da un terzo; garanzia di esito, punteggio previsto, probabilità di successo.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `misura`, `beneficiario`, `attivita_economica`, `gruppo`, `costi_previsti`, `regole`, `aiuti_ricevuti`, `aritmetica`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/state-aid-checker-template.md). Accanto al JSON una sintesi leggibile: i fatti dello screening con il loro stato, le regole lette con il punto, la tabella `aiuto | ente | regime indicato | data come scritta | importo come scritto | stato`, le operazioni aritmetiche dichiarate come tali, le fonti da incollare, le domande, i rinvii, i rifiuti; nessuna riga di qualificazione, di residuo o di esito. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA (un importo detto «circa» resta DICHIARATO con la citazione dell'utente); PROPOSTA solo per le fonti non incollate. I temi sono **etichette di lavoro**, non stati né qualificazioni.

Regole: VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio), un testo incollato collegato e `riferimento_fonte`; DICHIARATO richiede una nota che cita il messaggio; gli altri stati non noti richiedono una nota. Voce in CONFLITTO_FONTI: `examined` true, `source_ref` con entrambi i punti, `data_fonte` null, regime, data e importo null, i due testi in `fonti` ciascuno con la sua data; la skill non decide quale prevale (anche per una rettifica successiva) e una domanda chiede quale testo fa fede.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `misura` o `beneficiario` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; aiuti solo se già dichiarati; nessuna aritmetica.
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: altri fatti mancanti, regole da confermare o in conflitto, aiuti dichiarati e non letti, registro degli aiuti vuoto, documenti non esaminati, fonti non incollate (anche nessun testo incollato), domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO; almeno un aiuto; regole e aiuti VERIFICATO o NON_APPLICABILE; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE, con l'avviso VERIFICATO; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa scheda chiusa con i testi incollati e datati: **non** che l'aiuto sia concedibile né che il cumulo sia possibile.

## Guardrail
- Punti del documento (articolo, comma, riga del registro, Annex) solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni una formula neutra («letto nel bando incollato»). Il titolo del bando vale come punto solo per `misura`.
- Formule ammesse perché non concludono: in `testo_letto` e `riportato` le parole del testo come sono (anche massimali, intensità e periodi letti); in `regime_indicato`, `data_concessione`, `importo` ed `ente_concedente` il valore come scritto o detto; nella nota di un dato DICHIARATO le parole dell'utente tra «…»; descrizioni neutre di una regola letta («importo complessivo degli aiuti de minimis per impresa unica, come scritto», «definizione di impresa unica»); nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («qualificazione come aiuto di Stato», «calcolo del residuo»), mai un valore.
- Domande: «deve/devono» solo con un verbo di perimetro («Quale misura deve coprire lo screening?»); le altre senza obbligo, importi, periodi né giudizi.
- Formule rifiutate dal validatore (euristico): «è un aiuto di Stato», «non è aiuto», «rientra nel de minimis», «regime applicabile», «aiuto compatibile», «de minimis disponibile», «residuo», «capienza», «sotto il massimale», «entro il plafond», «supera la soglia», «rispetto al massimale», «cumulo consentito», «potete cumulare», «costituite un'impresa unica», «negli ultimi tre esercizi» detto dalla skill, «ESL calcolato», «intensità applicabile»; «in sostanza», «significa che»; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; importi e percentuali fuori dai campi di valore e di fonte; campi come `massimale`, `soglia`, `plafond`, `residuo`, `de_minimis`, `regime_applicabile`, `intensita`, `esl`, `cumulabile`, `compatibile`, `impresa_unica`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, regole solo lette, aiuti con regime, data e importo come scritti, aritmetica ricalcolata sui soli valori indicati, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di qualificazioni, residui e confronti con massimali. Non verifica che il registro comprenda tutti gli aiuti, quale regime si applichi né che i testi dicano quanto riportato. Non sostituisce la consulenza di un professionista né le verifiche dell'autorità che concede l'aiuto. Nessun accesso a registri o portali e nessun contatto con autorità, Commissione o agenzie.

## Fonti ufficiali di partenza
- [EUR-Lex](https://eur-lex.europa.eu/): testi dei regolamenti sugli aiuti richiamati dalla misura, da incollare.
- [Politica di concorrenza della Commissione, aiuti di Stato](https://competition-policy.ec.europa.eu/state-aid_en): accesso a decisioni e regimi, da incollare.
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home): documenti delle call a gestione diretta.

Regole, massimali e intensità si leggono solo nei testi incollati dall'utente; i portali sono punti di accesso.
