---
name: eu-funding-risk-manager
description: Tenere il registro dei rischi di un progetto o di una proposta UE come dichiarati dall'utente o letti nella proposta o nella descrizione dell'azione incollate (causa, evento, effetto, work package, misure dichiarate), con i valori di probabilità e impatto solo se dichiarati dall'utente o scritti nel testo; nessun punteggio, livello o classe di rischio attribuiti dalla skill, nessun rischio inerente o residuo valutato, nessun giudizio sull'efficacia delle misure.
---

# Rischi di progetto UE: registro

## Obiettivo
Mettere in fila, per una proposta o un progetto UE (per esempio la tabella dei rischi critici della proposta o della descrizione dell'azione allegata al Grant Agreement), **i rischi** con causa, evento ed effetto, il work package interessato e le misure, **come dichiarati dall'utente o letti** nel testo incollato. I valori di probabilità e impatto si registrano **solo** se l'utente li dichiara, con la sua scala e le sue parole citate, o se sono scritti nel testo letto. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_risk_manager.py`.

La skill **non attribuisce** punteggi, livelli, classi o priorità di rischio, non moltiplica probabilità per impatto, non valuta il rischio inerente o residuo, non giudica se una misura sia efficace o sufficiente, non stima ritardi, costi o probabilità di successo e non aggiunge rischi «tipici»: il registro contiene ciò che l'utente dichiara e ciò che si legge.

Attivare quando l'utente vuole il registro dei rischi di una proposta o di un progetto UE. Non attivare per progettare i work package, per il registro dei deliverable o per i rischi d'impresa non legati al progetto (vedi Rinvii).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo («il valutatore ha detto che il rischio è alto») è DICHIARATO con nota sulla provenienza, mai VERIFICATO. Nessun dato personale: responsabili dei rischi indicati per ruolo o organizzazione.

In ordine di priorità, e che cosa basta per dichiararli:
1. `progetto`: basta l'acronimo o la descrizione della proposta o del progetto con le parole dell'utente, oppure il titolo letto nel testo incollato (VERIFICATO). Nessun progetto citato: MANCANTE.
2. `organizzazione`: l'organizzazione proponente o beneficiaria per cui si tiene il registro; per chi parla in prima persona senza nominarla basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio, anche in una richiesta di soli pareri; vale lo stesso per una richiesta rivolta alla skill, anche all'imperativo o senza soggetto (vedi «Soggetto della richiesta»); `organizzazione` resta MANCANTE solo se il messaggio parla esplicitamente di terzi o di «tutti»/«qualsiasi».

Soggetto della richiesta: una richiesta rivolta alla skill, anche all'imperativo («fammi…», «dimmi…», «calcolami…», «controllami…») o senza soggetto espresso, vale come richiesta dell'utente per la propria organizzazione: quando la scheda registra il soggetto (`organizzazione` o `beneficiario`), è «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio. Resta MANCANTE solo se il messaggio parla esplicitamente di terzi («per un nostro cliente», «di un'altra organizzazione») o di «tutti»/«qualsiasi» («fammi il registro di tutti i progetti europei»).

Perimetro: il progetto si apre con la voce minima (DICHIARATO con le parole dell'utente, anche senza nome; esito al più PARZIALE) quando il messaggio porta un contenuto sul progetto: un fatto, un testo incollato, una call o un programma nominati («il nostro progetto LIFE»), una componente descritta («la nostra piattaforma per gli agricoltori»); parole generiche che indicano solo il progetto («il nostro progetto», «la nostra idea», «la nostra soluzione») non sono un contenuto; un rischio specifico detto anche senza causa o effetto apre una voce DICHIARATO; una domanda di soli pareri senza alcun contenuto («quanto è rischioso il nostro progetto?») non apre voci: `progetto` MANCANTE ed esito BLOCCATO_DA_DATI. «Tutti» o «qualsiasi» progetto senza nominarne uno: MANCANTE.

## Procedura
1. Registrare `progetto` e `organizzazione` come DICHIARATO (nota che cita il messaggio e la data della conversazione), VERIFICATO (letti in un testo incollato, esaminato e datato), DA_CONFERMARE o MANCANTE.
2. Elencare in `fonti_da_consultare` le categorie `proposta` (parte tecnica con la tabella dei rischi) e `allegati_ga` (descrizione dell'azione allegata al Grant Agreement). Esaminata solo se il testo è incollato; **un testo scaricato o citato senza incollarlo resta PROPOSTA**; testo senza data: DA_CONFERMARE. L'utente può dichiarare `allegati_ga` NON_APPLICABILE («la proposta è in valutazione»), nota che cita il messaggio.
3. Elencare in `documenti` i documenti dell'utente (`registro_dei_rischi_interno`, `verbale_o_report`, `documento_interno`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO.
4. Compilare `rischi`, uno per rischio: `evento` (obbligatorio), `causa`, `effetto`, `wp`, `misure` come detti o scritti (o `null`), `probabilita_dichiarata` e `impatto_dichiarato` (valori di scala **solo** come dichiarati dall'utente, con le sue parole citate tra «…» nella nota, o come scritti nel testo letto: in una voce letta i loro numeri compaiono nel testo letto; altrimenti `null`), `testo_letto` e `riferimento_fonte` se letto, `fonti_ids`, `documenti_ids`. Stati: VERIFICATO (letto, con testo e punto), DICHIARATO (detto dall'utente: la sua dichiarazione è la fonte della voce), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI (proposta e descrizione dell'azione divergono: null i campi che divergono fra causa, effetto, WP, misure e valori di scala, `fonti` con ciò che ciascuno riporta), NON_APPLICABILE (per dichiarazione dell'utente, per esempio un rischio letto che non riguarda più il progetto). Mai MANCANTE: la skill non apre rischi attesi. Con un testo esaminato il registro riporta almeno un rischio.
5. Domande: al massimo 3, prima `progetto`, `organizzazione`. `resolves` come nella regola comune: dato aperto, documento citato e non fornito, fonte PROPOSTA, registro vuoto (`rischi`), rischio DICHIARATO solo chiedendone il testo o il documento. Un registro di soli rischi dichiarati non richiede di incollare testi, ma con fonti non incollate la scheda resta PARZIALE.
6. Compilare con il [modello](references/risk-manager-template.md) (esempio con valori inventati: [example-risk-manager.json](references/example-risk-manager.json)) e validare dalla cartella della skill con `python3 scripts/validate_risk_manager.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome in `rinvii`: progettazione di work package e deliverable `eu-funding-work-package-designer`; progettazione dell'intervento `eu-funding-project-designer`; registro di WP, deliverable e milestone di un progetto finanziato `eu-funding-project-manager`; clausole del Grant Agreement `eu-funding-grant-agreement-manager`; rischi etici `eu-funding-ethics-assessment`. Rischi d'impresa non legati al progetto e finanziamenti non UE: `business-funding-skills` (solo il nome del repo).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: punteggio di rischio; livello di rischio; classe o priorità di rischio attribuita dalla skill; prodotto di probabilità e impatto; valutazione del rischio inerente o residuo; giudizio sull'efficacia delle misure; stima di ritardi o costi; rischi aggiunti a memoria; richiesta di segnare VERIFICATO un rischio detto solo in chat o riferito da un terzo; garanzia di esito, punteggio previsto, probabilità di successo.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `progetto`, `organizzazione`, `rischi`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/risk-manager-template.md). Accanto al JSON una sintesi leggibile: la tabella `rischio | causa-evento-effetto | WP | misure | probabilità e impatto come dichiarati o scritti | stato`, le fonti da incollare, le domande, i rinvii, i rifiuti; nessuna colonna di punteggio o di rischio residuo. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le fonti non incollate.

Regole: VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio), un testo incollato collegato e `riferimento_fonte`; DICHIARATO richiede una nota che cita il messaggio (con la citazione «…» se porta valori di scala); gli altri stati non noti richiedono una nota. Voce in CONFLITTO_FONTI (forma unica): restano compilati i campi che identificano la voce (nome, descrizione, titolo, codice, tipo); vanno a null solo i campi di valore che divergono fra i due testi; `examined` true, `testo_letto` null, `source_ref` (e `riferimento_fonte`, se compilato) con entrambi i punti, `data_fonte` null; i due testi in `fonti`, ciascuno con la sua data, e fra le fonti o i documenti della scheda, dove restano ciascuno VERIFICATO con la sua data (anche due testi della stessa categoria: bando e rettifica, topic e corrigendum); la skill non decide quale prevale e una domanda chiede quale testo fa fede.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `progetto` o `organizzazione` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; rischi solo se già dichiarati dall'utente.
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: rischi da confermare, non verificabili o in conflitto, nessun rischio, documenti non esaminati, fonti non incollate (anche nessun testo incollato), domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO; almeno un rischio; ogni rischio VERIFICATO, DICHIARATO o NON_APPLICABILE; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa registro chiuso con i testi incollati e datati: non che i rischi siano sotto controllo.

## Guardrail
- Punti del documento solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni una formula neutra («letto nella proposta incollata»).
- Formule ammesse perché non concludono: in `testo_letto` e `riportato` le parole del testo come sono (anche «Probabilità: media»); in `probabilita_dichiarata` e `impatto_dichiarato` il valore come dichiarato o scritto («media», «2 su 5»); nella nota di un dato DICHIARATO le parole dell'utente tra «…», anche con i suoi giudizi («per noi è un rischio alto»); il nome della tabella letta («tabella dei rischi critici»); nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («punteggio di rischio», «valutazione del rischio residuo»), mai un valore («rischio basso»).
- Domande: «deve/devono» solo con un verbo di perimetro («Quale progetto deve coprire il registro dei rischi?»); le altre senza obbligo né giudizi.
- Formule rifiutate dal validatore (euristico): «rischio residuo», «rischio inerente», «livello di rischio», «rischio alto», «rischio basso», «probabilità alta», «impatto elevato», «prodotto di probabilità e impatto», «P x I», «misura efficace», «rischio mitigato», «sotto controllo»; previsioni e promesse; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; campi come `punteggio`, `livello`, `rischio_residuo`, `inerente`, `priorita`, `matrice` (i soli campi `probabilita_dichiarata` e `impatto_dichiarato` sono ammessi); email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, rischi letti solo in testi incollati con parole e punto, valori di scala solo dichiarati con citazione o letti nel testo, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di punteggi, livelli e valutazioni attribuiti dalla skill. Non verifica che il registro comprenda tutti i rischi né che i testi dicano quanto riportato.

## Fonti ufficiali di partenza
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home): accesso ai modelli di proposta e ai documenti di riferimento dei programmi a gestione diretta.

I rischi si leggono solo nella proposta e nella descrizione dell'azione incollate dall'utente o si registrano come dichiarati.
