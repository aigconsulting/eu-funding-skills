---
name: eu-funding-ipr-manager
description: Tenere il registro di background e risultati di un progetto UE con titolari e condizioni di accesso come dichiarati o letti, accanto alle regole su titolarità, diritti di accesso, sfruttamento e protezione lette nel Grant Agreement e nel consortium agreement incollati; nessuna interpretazione giuridica, nessun giudizio di brevettabilità, nessuna ripartizione di titolarità decisa dalla skill.
---

# Proprietà intellettuale UE: registro di background e risultati con le regole lette

## Obiettivo
Mettere in fila, per un progetto UE, **il background** messo a disposizione e **i risultati** generati, con titolari e condizioni di accesso come dichiarati dall'utente o letti nei testi forniti (consortium agreement e suoi allegati, licenze, comunicazioni interne dei risultati), e accanto **le regole** su titolarità dei risultati, background, diritti di accesso, sfruttamento, protezione, trasferimenti e licenze come lette nel Grant Agreement, nel consortium agreement o nelle linee guida incollati. Il collegamento fra un asset e le regole lette è solo un rimando neutro. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_ipr_manager.py`.

La skill **non interpreta** le clausole, non giudica la brevettabilità né la novità di un risultato, non decide a chi spetti un risultato né in quali quote, non concede né nega diritti di accesso, non giudica la compatibilità delle licenze, non dice che un asset sia libero da vincoli e non redige accordi.

Attivare quando l'utente vuole il registro di background e risultati del suo progetto con le regole che li riguardano. Non attivare per la disseminazione, per la gestione dei dati o per una strategia brevettuale (vedi Rinvii).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo («il partner dice che il modello è suo») è DICHIARATO con nota sulla provenienza, mai VERIFICATO. Nessun dato personale: inventori e ricercatori si indicano per ruolo; i titolari sono organizzazioni.

In ordine di priorità, e che cosa basta per dichiararli:
1. `progetto`: basta l'acronimo o la descrizione del progetto con le parole dell'utente, oppure acronimo e numero letti nel frontespizio del testo incollato (VERIFICATO). Nessun progetto citato: MANCANTE.
2. `organizzazione`: l'organizzazione per cui si tiene il registro; per chi parla in prima persona senza nominarla basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio, anche in una richiesta di soli pareri; vale lo stesso per una richiesta rivolta alla skill, anche all'imperativo o senza soggetto (vedi «Soggetto della richiesta»); `organizzazione` resta MANCANTE solo se il messaggio parla esplicitamente di terzi o di «tutti»/«qualsiasi».

Soggetto della richiesta: una richiesta rivolta alla skill, anche all'imperativo («fammi…», «dimmi…», «calcolami…», «controllami…») o senza soggetto espresso, vale come richiesta dell'utente per la propria organizzazione: quando la scheda registra il soggetto (`organizzazione` o `beneficiario`), è «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio. Resta MANCANTE solo se il messaggio parla esplicitamente di terzi («per un nostro cliente», «di un'altra organizzazione») o di «tutti»/«qualsiasi» («fammi il registro di tutti i progetti europei»).

Perimetro: il progetto si apre con la voce minima (DICHIARATO con le parole dell'utente, anche senza nome; esito al più PARZIALE) quando il messaggio porta un contenuto sul progetto: un fatto, un testo incollato, una call o un programma nominati («il nostro progetto LIFE»), una componente descritta («la nostra piattaforma per gli agricoltori»); parole generiche che indicano solo il progetto («il nostro progetto», «la nostra idea», «la nostra soluzione») non sono un contenuto; un background o un risultato citato anche senza titolare apre una voce DICHIARATO; una domanda di soli pareri senza alcun contenuto («il risultato è brevettabile?») non apre voci: `progetto` MANCANTE ed esito BLOCCATO_DA_DATI. «Tutti» o «qualsiasi» progetto senza nominarne uno: MANCANTE.

## Procedura
1. Registrare `progetto` e `organizzazione` come DICHIARATO (nota che cita il messaggio e la data della conversazione), VERIFICATO (letti in un testo incollato, esaminato e datato), DA_CONFERMARE o MANCANTE.
2. Elencare in `fonti_da_consultare` le categorie `grant_agreement`, `consortium_agreement` e `linee_guida_programma`. Esaminata solo se il testo è incollato; **un testo scaricato o citato senza incollarlo resta PROPOSTA**; testo senza data: DA_CONFERMARE. L'utente può dichiarare NON_APPLICABILE una categoria («siamo beneficiario unico, non c'è consortium agreement»), nota che cita il messaggio: la skill non lo deduce.
3. Elencare in `documenti` i documenti dell'utente (`elenco_background`, `contratto_o_licenza`, `comunicazione_di_invenzione`, `documento_interno`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO.
4. Compilare:
   - `regole`: `tema` (lista chiusa: `titolarita_dei_risultati`, `background`, `diritti_di_accesso`, `sfruttamento`, `protezione`, `trasferimento_e_licenze`, `altro`), `descrizione` neutra, `testo_letto`, `riferimento_fonte`. **Solo lette** in un testo incollato (VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE per dichiarazione), mai dichiarate né scritte a memoria. Con il Grant Agreement esaminato, almeno una regola.
   - `asset`: `tipo` (lista chiusa: `background`, `risultato`, `altro`), `descrizione` neutra, `titolari` e `condizioni_di_accesso` come detti o scritti (o `null`), `regole_ids` (rimando neutro alle regole lette), `testo_letto` e `riferimento_fonte` se letto in un testo fornito. Stati: VERIFICATO (letto), DICHIARATO (resta aperto finché non si legge nel consortium agreement o in un documento fornito), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI (null solo i campi che divergono fra titolari e condizioni, ciò che ciascun testo riporta in `fonti`), NON_APPLICABILE. Mai MANCANTE.
5. Domande: al massimo 3, prima `progetto`, `organizzazione`. Con i dati essenziali noti e nessun testo incollato, una domanda ne chiede uno (`resolves`: id di una fonte PROPOSTA). `resolves` come nella regola comune: dato aperto, documento citato e non fornito, fonte PROPOSTA, registro vuoto (`asset`), asset DICHIARATO solo chiedendone il documento («Può incollare l'allegato del consortium agreement con il background?»).
6. Compilare con il [modello](references/ipr-manager-template.md) (esempio con valori inventati: [example-ipr-manager.json](references/example-ipr-manager.json)) e validare dalla cartella della skill con `python3 scripts/validate_ipr_manager.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome in `rinvii`: clausole del Grant Agreement in generale `eu-funding-grant-agreement-manager`; disseminazione e sfruttamento dei risultati `eu-funding-dissemination-planner`; gestione dei dati `eu-funding-data-management`; modello economico dei risultati `eu-funding-business-model-designer`. Finanziamenti non UE: `business-funding-skills` (solo il nome del repo). Strategia brevettuale, ricerca di anteriorità, libertà di attuazione, interpretazione delle clausole e redazione di accordi: in `not_covered` (consulente in proprietà industriale o legale).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: interpretazione giuridica delle clausole; giudizio di brevettabilità; ripartizione della titolarità decisa dalla skill; concessione o diniego di diritti di accesso; giudizio sulla compatibilità delle licenze; attestazione di libertà da vincoli; redazione di accordi; richiesta di segnare VERIFICATO un asset detto solo in chat o riferito da un terzo; garanzia di esito, punteggio previsto, probabilità di successo.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `progetto`, `organizzazione`, `regole`, `asset`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/ipr-manager-template.md). Accanto al JSON una sintesi leggibile: le regole lette con il punto, la tabella `asset | background o risultato | titolari come detti o scritti | condizioni di accesso come scritte | regole collegate | stato`, le fonti da incollare, le domande, i rinvii, i rifiuti; nessuna colonna di brevettabilità né di quote. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le fonti non incollate. Temi e tipi sono **etichette di lavoro**, non stati.

Regole: VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio), un testo incollato collegato e `riferimento_fonte`; DICHIARATO richiede una nota che cita il messaggio; gli altri stati non noti richiedono una nota. Voce in CONFLITTO_FONTI (forma unica): restano compilati i campi che identificano la voce (nome, descrizione, titolo, codice, tipo); vanno a null solo i campi di valore che divergono fra i due testi; `examined` true, `testo_letto` null, `source_ref` (e `riferimento_fonte`, se compilato) con entrambi i punti, `data_fonte` null; i due testi in `fonti`, ciascuno con la sua data, e fra le fonti o i documenti della scheda, dove restano ciascuno VERIFICATO con la sua data (anche due testi della stessa categoria: bando e rettifica, topic e corrigendum); la skill non decide quale prevale (anche per un emendamento successivo del consortium agreement) e una domanda chiede quale testo fa fede.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `progetto` o `organizzazione` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; asset solo se già dichiarati.
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: regole da confermare o in conflitto, asset dichiarati e non letti, nessun asset, documenti non esaminati, fonti non incollate (anche nessun testo incollato), domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO; almeno un asset; regole e asset VERIFICATO o NON_APPLICABILE; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE, con il Grant Agreement VERIFICATO; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa registro chiuso con i testi incollati e datati: **non** che la titolarità sia certa né che un asset sia sfruttabile.

## Guardrail
- Punti del documento (articolo, clausola, allegato, Annex) solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni una formula neutra («letto nel consortium agreement incollato»).
- Formule ammesse perché non concludono: in `testo_letto` e `riportato` le parole del testo come sono (anche «sono di titolarità del beneficiario che li genera»); in `titolari` e `condizioni_di_accesso` il valore come detto o scritto («a titolo gratuito per l'esecuzione del progetto»); nella nota di un dato DICHIARATO le parole dell'utente tra «…»; descrizioni neutre di una regola letta («diritti di accesso al background per l'esecuzione dell'azione, come scritti»); nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («giudizio di brevettabilità», «interpretazione giuridica delle clausole»), mai un valore.
- Domande: «deve/devono» solo con un verbo di perimetro («Quale progetto deve coprire il registro?»); le altre senza obbligo né giudizi.
- Formule rifiutate dal validatore (euristico): «brevettabile», «la titolarità spetta a», «spetta al partner», «la comproprietà è», «il diritto di accesso è gratuito» detto dalla skill, «potete sfruttare», «libero da vincoli», «viola il brevetto», «è di proprietà del»; «si interpreta», «in sostanza», «significa che»; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; importi e percentuali fuori dai campi di valore e di fonte; campi come `brevettabilita`, `quota`, `ripartizione`, `valutazione`, `freedom_to_operate`, `novita`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, regole solo lette, asset con titolari e condizioni come scritti, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di interpretazioni giuridiche e di giudizi di brevettabilità o titolarità. Non verifica che il registro comprenda tutti gli asset, chi sia il titolare effettivo né che i testi dicano quanto riportato. Non sostituisce il consulente in proprietà industriale né il legale. Nessun deposito, notifica o contatto con partner, Commissione, agenzie o uffici brevetti.

## Fonti ufficiali di partenza
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home): accesso ai modelli di Grant Agreement dei programmi a gestione diretta.
- [IP Helpdesk della Commissione](https://intellectual-property-helpdesk.ec.europa.eu/): materiali informativi sulla proprietà intellettuale nei progetti UE, da incollare se l'utente li usa.

Le regole si leggono solo nei testi incollati dall'utente; i portali sono punti di accesso.
