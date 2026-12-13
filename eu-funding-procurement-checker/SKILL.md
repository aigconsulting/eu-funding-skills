---
name: eu-funding-procurement-checker
description: Tenere il registro di acquisti e subappalti di un progetto UE, con importo e procedura come dichiarati o letti nei documenti forniti, accanto alle regole su acquisti, subappalti e conflitti di interessi lette solo nel testo incollato (Grant Agreement, allegati, normativa sugli appalti, guida del programma); nessuna conclusione di conformità alle regole sugli appalti, nessuna soglia a memoria, aritmetica solo sui valori indicati.
---

# Acquisti e subappalti UE: registro con le regole lette

## Obiettivo
Mettere in fila, per un progetto UE finanziato, **gli acquisti di beni e servizi e i subappalti** del beneficiario, con descrizione, importo e procedura come dichiarati dall'utente o letti nei documenti forniti (contratto, ordine, offerte, documenti di procedura) o negli allegati del Grant Agreement, e accanto **le regole** su acquisti, subappalti, conflitti di interessi, procedure e documentazione come lette nel testo incollato (Grant Agreement, allegati, normativa sugli appalti richiamata, guida del programma o dell'autorità di gestione). Il collegamento fra un acquisto e le regole lette è solo un rimando neutro. Le somme fra importi indicati si mostrano come aritmetica sui valori indicati. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_procurement_checker.py`.

La skill **non conclude** che un acquisto o una procedura siano conformi, corretti o legittimi, non scrive soglie a memoria né confronta importi con soglie, non giudica frazionamenti o conflitti di interessi, non dice se un costo sia ammissibile, non sceglie fornitori, non avvia procedure e non contatta nessuno.

Attivare quando l'utente vuole il registro dei propri acquisti e subappalti con le regole che li riguardano. Non attivare per le clausole del Grant Agreement in generale, per il reporting o per un audit (vedi Rinvii), né per partecipare a una gara come operatore economico.

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo («il consulente dice che l'affidamento diretto va bene») è DICHIARATO con nota sulla provenienza, mai VERIFICATO. Nessun dato personale: fornitori persone fisiche, commissari e dichiaranti si indicano per ruolo.

In ordine di priorità, e che cosa basta per dichiararli:
1. `progetto`: basta l'acronimo o la descrizione con le parole dell'utente, oppure acronimo e numero letti nel frontespizio dei dati del testo incollato (VERIFICATO). Nessun progetto citato: MANCANTE.
2. `beneficiario`: l'organizzazione che acquista; per chi parla in prima persona senza nominarla basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio, anche in una richiesta di soli pareri; vale lo stesso per una richiesta rivolta alla skill, anche all'imperativo o senza soggetto (vedi «Soggetto della richiesta»); `beneficiario` resta MANCANTE solo se il messaggio parla esplicitamente di terzi o di «tutti»/«qualsiasi». La natura del beneficiario (amministrazione aggiudicatrice o soggetto privato) si registra solo come dichiarata o letta, mai dedotta.

Soggetto della richiesta: una richiesta rivolta alla skill, anche all'imperativo («fammi…», «dimmi…», «calcolami…», «controllami…») o senza soggetto espresso, vale come richiesta dell'utente per la propria organizzazione: quando la scheda registra il soggetto (`organizzazione` o `beneficiario`), è «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio. Resta MANCANTE solo se il messaggio parla esplicitamente di terzi («per un nostro cliente», «di un'altra organizzazione») o di «tutti»/«qualsiasi» («fammi il registro di tutti i progetti europei»).

Perimetro: il progetto si apre con la voce minima (DICHIARATO con le parole dell'utente, anche senza nome; esito al più PARZIALE) quando il messaggio porta un contenuto sul progetto: un fatto, un testo incollato, una call o un programma nominati («il nostro progetto LIFE»), una componente descritta («la nostra piattaforma per gli agricoltori»); parole generiche che indicano solo il progetto («il nostro progetto», «la nostra idea», «la nostra soluzione») non sono un contenuto; un acquisto specifico citato anche senza importo apre una voce DICHIARATO; una domanda di soli pareri senza alcun contenuto («serve la gara?») non apre voci: `progetto` MANCANTE ed esito BLOCCATO_DA_DATI. «Tutti» o «qualsiasi» acquisto o progetto senza nominarne uno: MANCANTE.

## Procedura
1. Registrare `progetto` e `beneficiario` come DICHIARATO (nota che cita il messaggio e la data della conversazione), VERIFICATO (letti in un testo incollato, esaminato e datato), DA_CONFERMARE o MANCANTE.
2. Elencare in `fonti_da_consultare` le categorie `grant_agreement`, `allegati_ga`, `normativa_appalti` (testo della normativa sugli appalti richiamata, se l'utente lo indica) e `linee_guida_programma`. Esaminata solo se il testo è incollato; **un testo scaricato o citato senza incollarlo resta PROPOSTA**; testo senza data: DA_CONFERMARE. L'utente può dichiarare NON_APPLICABILE una categoria («non siamo un'amministrazione aggiudicatrice»), nota che cita il messaggio: la skill non lo deduce.
3. Elencare in `documenti` i documenti dell'utente (`contratto_o_ordine`, `offerta_o_preventivo`, `documento_di_procedura`, `dichiarazione_di_interessi`, `documento_interno`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO.
4. Compilare:
   - `regole`: `tema` (lista chiusa: `acquisti_di_beni_e_servizi`, `subappalto`, `conflitto_di_interessi`, `procedura`, `documentazione`, `altro`), `descrizione` neutra, `testo_letto` (anche con importi e soglie come scritti), `riferimento_fonte`. **Solo lette** in un testo incollato (VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE per dichiarazione), mai dichiarate né scritte a memoria.
   - `acquisti`: `tipo` (lista chiusa: `acquisto_di_beni_o_servizi`, `subappalto`, `altro`), `descrizione`, `procedura` come detta o letta, `importo` come scritto o detto con `numero` (un numero che compare nell'importo) e `unita` (`euro` o `altro`), `regole_ids` (rimando neutro alle regole lette che riguardano la voce), `testo_letto` e `riferimento_fonte` se letto in un documento fornito o negli allegati. Stati: VERIFICATO (letto), DICHIARATO (resta aperto finché il documento non è fornito), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE. Mai MANCANTE.
   - `aritmetica`: solo fra acquisti DICHIARATO o VERIFICATO dello stesso `tipo` e unità, con il risultato ricalcolato; la descrizione dice «aritmetica sui valori indicati» e non confronta il risultato con regole o limiti; nessuna operazione in una scheda bloccata.
5. Domande: al massimo 3, prima `progetto`, `beneficiario`. Con i dati essenziali noti e nessun testo incollato, una domanda ne chiede uno (`resolves`: id di una fonte PROPOSTA). `resolves` come nella regola comune: dato aperto, documento citato e non fornito, fonte PROPOSTA, registro vuoto (`acquisti`), acquisto DICHIARATO solo chiedendone il documento («Può fornire il contratto di fornitura?»).
6. Compilare con il [modello](references/procurement-checker-template.md) (esempio con valori inventati: [example-procurement-checker.json](references/example-procurement-checker.json)) e validare dalla cartella della skill con `python3 scripts/validate_procurement_checker.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome in `rinvii`: clausole del Grant Agreement `eu-funding-grant-agreement-manager`; costi dichiarati nel reporting `eu-funding-reporting-manager`; evidenze per un audit `eu-funding-audit-readiness`; aiuti di Stato `eu-funding-state-aid-checker`; gare d'appalto come operatore economico: `not_covered`. Finanziamenti nazionali o regionali non UE: `business-funding-skills` (solo il nome del repo). Lettura giuridica della normativa sugli appalti: in `not_covered` (professionista abilitato).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: conclusione di conformità alle regole sugli appalti; giudizio sulla procedura; soglia a memoria; confronto con le soglie; giudizio sul frazionamento; giudizio sul conflitto di interessi; calcolo dell'ammissibilità dei costi; scelta del fornitore; avvio di procedure o contatti con fornitori, Commissione, agenzia o autorità; richiesta di segnare VERIFICATO un acquisto detto solo in chat; garanzia di esito, punteggio previsto, probabilità.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `progetto`, `beneficiario`, `regole`, `acquisti`, `aritmetica`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/procurement-checker-template.md). Accanto al JSON una sintesi leggibile: le regole lette con il punto, la tabella `acquisto | tipo | procedura come detta o letta | importo come scritto | regole collegate | stato`, le operazioni aritmetiche dichiarate come tali, le fonti da incollare, le domande, i rinvii, i rifiuti; nessuna riga di conformità. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le fonti non incollate. Temi e tipi sono **etichette di lavoro**, non stati.

Regole: VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio), un testo incollato collegato e `riferimento_fonte`; DICHIARATO richiede una nota che cita il messaggio; gli altri stati non noti richiedono una nota. Voce in CONFLITTO_FONTI (forma unica): restano compilati i campi che identificano la voce (nome, descrizione, titolo, codice, tipo); vanno a null solo i campi di valore che divergono fra i due testi; `examined` true, `testo_letto` null, `source_ref` (e `riferimento_fonte`, se compilato) con entrambi i punti, `data_fonte` null; i due testi in `fonti`, ciascuno con la sua data, e fra le fonti o i documenti della scheda, dove restano ciascuno VERIFICATO con la sua data (anche due testi della stessa categoria: bando e rettifica, topic e corrigendum); la skill non decide quale prevale e una domanda chiede quale testo fa fede.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `progetto` o `beneficiario` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; acquisti solo se già dichiarati; nessuna aritmetica.
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: regole da confermare o in conflitto, acquisti dichiarati e non letti, nessun acquisto, documenti non esaminati, fonti non incollate (anche nessun testo incollato), domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO; almeno un acquisto; regole e acquisti VERIFICATO o NON_APPLICABILE; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE, con il Grant Agreement VERIFICATO; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa registro chiuso con i testi incollati e datati: **non** che gli acquisti siano conformi.

## Guardrail
- Punti del documento solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni una formula neutra («letto nel Grant Agreement incollato»).
- Formule ammesse perché non concludono: in `testo_letto` e `riportato` le parole del testo come sono (anche soglie e importi letti); in `importo` e `procedura` il valore come scritto o detto; nella nota di un dato DICHIARATO le parole dell'utente tra «…»; descrizioni neutre di una regola letta («regola sul miglior rapporto qualità-prezzo e sulla prevenzione dei conflitti di interessi»); nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («conclusione di conformità», «confronto con le soglie»), mai un valore.
- Domande: «deve/devono» solo con un verbo di perimetro («Quale progetto deve coprire il registro?»); le altre senza obbligo, importi né giudizi.
- Formule rifiutate dal validatore (euristico): «sotto la soglia», «sopra soglia», «supera la soglia», «la procedura è corretta», «affidamento legittimo», «conforme», «frazionamento evidente», «non c'è conflitto di interessi», «rispetta le regole», «best value rispettato», «costo ammissibile»; «in sostanza», «significa che»; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; importi e percentuali fuori dai campi di valore e di fonte; campi come `soglia`, `conformita`, `legittimita`, `frazionamento`, `regolarita`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, regole solo lette, acquisti con importo e procedura come scritti, aritmetica ricalcolata sui soli valori indicati, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di conclusioni di conformità e di soglie. Non verifica che il registro comprenda tutti gli acquisti, quale normativa si applichi né che i testi dicano quanto riportato. Non sostituisce la consulenza legale. Nessuna procedura avviata né contatto con fornitori, Commissione, agenzie o autorità.

## Fonti ufficiali di partenza
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home): accesso ai documenti di riferimento dei programmi a gestione diretta.
- [EUR-Lex](https://eur-lex.europa.eu/): testi della normativa UE, da incollare se l'utente indica che si applica.

Le regole si leggono solo nei testi incollati dall'utente; i portali sono punti di accesso.
