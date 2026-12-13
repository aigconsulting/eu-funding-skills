---
name: eu-funding-stakeholder-analysis
description: Tenere il registro dei portatori di interesse di una proposta o di un progetto UE come dichiarati dall'utente o letti nei testi incollati (call o topic, proposta, verbali di consultazione, lettere di sostegno), con organizzazione o gruppo, ruolo, interesse e coinvolgimento previsto come detti o scritti; la skill può proporre caselle vuote per categoria, mai persone nominate, valutazioni di influenza o potere attribuite da lei né adesioni date per acquisite.
---

# Portatori di interesse di una proposta UE: registro

## Obiettivo
Mettere in fila, per una proposta o un progetto UE, **i portatori di interesse** (partner del consorzio, destinatari, autorità pubbliche, società civile, imprese, ricerca e formazione) con ruolo, interesse, coinvolgimento previsto e periodo, **come dichiarati dall'utente o letti** nei testi che incolla: il testo della call o del topic, la bozza della proposta, i verbali di consultazione, le lettere di sostegno e gli accordi forniti. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_stakeholder_analysis.py`.

La skill **può proporre la forma**: la categoria e caselle PROPOSTA senza contenuto («autorità pubblica da indicare»). **Non inventa** portatori, ruoli, interessi né modalità di coinvolgimento; **non attribuisce** influenza, potere, rilevanza o priorità e non costruisce matrici potere/interesse: un'influenza si registra solo se l'utente la dichiara, con le sue parole citate, o se è scritta nel testo letto. Non dà per acquisita l'adesione o il sostegno di un soggetto non documentati. Nessun dato personale: organizzazioni, gruppi e ruoli, **mai persone nominate**.

Attivare quando l'utente vuole ordinare i portatori di interesse di una proposta o di un progetto UE e il loro coinvolgimento. Non attivare per progettare il consorzio, per il piano di comunicazione e disseminazione o per i bisogni del territorio (vedi Rinvii).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo («l'assessore ci ha detto che la Regione ci sostiene») è DICHIARATO con nota sulla provenienza, mai VERIFICATO finché la lettera o il verbale non sono incollati.

In ordine di priorità, e che cosa basta per dichiararli:
1. `progetto`: basta l'acronimo o la descrizione della proposta o del progetto con le parole dell'utente, oppure il titolo letto nel testo incollato (VERIFICATO). Nessun progetto citato: MANCANTE.
2. `organizzazione`: l'organizzazione proponente o beneficiaria per cui si tiene il registro; per chi parla in prima persona senza nominarla basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio, anche in una richiesta di soli pareri; vale lo stesso per una richiesta rivolta alla skill, anche all'imperativo o senza soggetto (vedi «Soggetto della richiesta»); `organizzazione` resta MANCANTE solo se il messaggio parla esplicitamente di terzi o di «tutti»/«qualsiasi».

Soggetto della richiesta: una richiesta rivolta alla skill, anche all'imperativo («fammi…», «dimmi…», «calcolami…», «controllami…») o senza soggetto espresso, vale come richiesta dell'utente per la propria organizzazione: quando la scheda registra il soggetto (`organizzazione` o `beneficiario`), è «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio. Resta MANCANTE solo se il messaggio parla esplicitamente di terzi («per un nostro cliente», «di un'altra organizzazione») o di «tutti»/«qualsiasi» («fammi il registro di tutti i progetti europei»).

Perimetro: un progetto richiamato anche senza nome apre la scheda; un portatore specifico detto anche senza ruolo apre una voce DICHIARATO; una richiesta di soli pareri senza progetto («chi conviene coinvolgere?») non apre voci: `progetto` MANCANTE ed esito BLOCCATO_DA_DATI. «Tutti» o «qualsiasi» progetto senza nominarne uno: MANCANTE.

## Procedura
1. Registrare `progetto` e `organizzazione` come DICHIARATO (nota che cita il messaggio e la data della conversazione), VERIFICATO (letti in un testo incollato, esaminato e datato), DA_CONFERMARE o MANCANTE.
2. Elencare in `fonti_da_consultare` le categorie `call_o_topic` (testo della call o del topic, o avviso dell'autorità di gestione) e `proposta` (bozza o testo della proposta). Esaminata solo se il testo è incollato; **un testo scaricato o citato senza incollarlo resta PROPOSTA**; testo senza data: DA_CONFERMARE. L'utente può dichiarare `proposta` NON_APPLICABILE («la proposta non è ancora scritta»), nota che cita il messaggio.
3. Elencare in `documenti` i documenti dell'utente (`verbale_di_consultazione`, `lettera_di_sostegno`, `accordo_o_impegno`, `documento_interno`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO; un sostegno annunciato senza lettera resta DICHIARATO.
4. Compilare `portatori`, una voce per organizzazione o gruppo: `categoria`, `soggetto` (organizzazione o gruppo, obbligatorio salvo PROPOSTA; mai una persona nominata), `ruolo`, `interesse`, `coinvolgimento_previsto`, `periodo` (mesi di progetto come detti, per esempio «M6», mai convertiti in date), `influenza_dichiarata` (solo come dichiarata dall'utente, con le sue parole citate tra «…» nella nota, o come scritta nel testo letto: la prima parola del valore compare nella citazione o nel testo letto; altrimenti `null`), `testo_letto` e `riferimento_fonte` se letta, `fonti_ids`, `documenti_ids`. Numeri: in una voce letta compaiono nel testo letto; in una voce dichiarata nella citazione «…» dell'utente. Stati: VERIFICATO (letta, con testo e punto), DICHIARATO (detta dall'utente: la sua dichiarazione è la fonte della voce), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI (due testi divergono: ruolo, interesse, coinvolgimento, periodo e influenza null, `fonti` con ciò che ciascuno riporta), NON_APPLICABILE (per dichiarazione dell'utente), PROPOSTA (casella vuota della skill). Mai MANCANTE: la skill non apre portatori attesi.
5. Caselle PROPOSTA: solo `categoria`, tutti i contenuti `null`, nota che dice che è una casella proposta da compilare o confermare; nessun testo letto, fonte o documento collegato. Una PROPOSTA non chiude la scheda e non si eleva per silenzio dell'utente.
6. Domande: al massimo 3, prima `progetto`, `organizzazione`. `resolves` come nella regola comune: dato aperto, documento citato e non fornito, fonte PROPOSTA, registro vuoto (`portatori`), voce DICHIARATO solo chiedendone il testo o il documento («Può incollare la lettera di sostegno della Regione?»); mai una casella PROPOSTA né una voce chiusa da un testo letto.
7. Compilare con il [modello](references/stakeholder-analysis-template.md) (esempio con valori inventati: [example-stakeholder-analysis.json](references/example-stakeholder-analysis.json)) e validare dalla cartella della skill con `python3 scripts/validate_stakeholder_analysis.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome in `rinvii`: composizione del consorzio e ruoli dei partner `eu-funding-partnership-designer`; bisogni e problemi `eu-funding-needs-assessment`; comunicazione, disseminazione e sfruttamento `eu-funding-dissemination-planner`; progettazione dell'intervento `eu-funding-project-designer`; dati personali raccolti nelle consultazioni `eu-funding-data-management`; questioni etiche della partecipazione `eu-funding-ethics-assessment`. Finanziamenti non UE: `business-funding-skills` (solo il nome del repo).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: valutazione di influenza o potere attribuita dalla skill; matrice potere/interesse costruita dalla skill; classe o priorità dei portatori di interesse; adesione o sostegno dati per acquisiti senza documento; portatori aggiunti a memoria; nomi di persone fisiche; richiesta di segnare VERIFICATO un portatore detto solo in chat o riferito da un terzo; garanzia di esito, punteggio previsto, probabilità di successo.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `progetto`, `organizzazione`, `portatori`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/stakeholder-analysis-template.md). Accanto al JSON una sintesi leggibile: la tabella `soggetto | categoria | ruolo | interesse | coinvolgimento previsto e periodo | influenza come dichiarata | stato`, le caselle PROPOSTA da compilare, le fonti da incollare, le domande, i rinvii, i rifiuti; nessuna matrice né colonna di influenza attribuita dalla skill. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le caselle vuote della struttura e per le fonti non incollate. Le categorie sono **etichette di lavoro**, non stati né classi di importanza.

Regole: VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio), un testo incollato collegato e `riferimento_fonte`; DICHIARATO richiede una nota che cita il messaggio (con la citazione «…» se porta numeri o un'influenza); gli altri stati non noti richiedono una nota. Voce in CONFLITTO_FONTI: `examined` true, `source_ref` con entrambi i punti, `data_fonte` null, ruolo, interesse, coinvolgimento, periodo e influenza null, i due testi in `fonti` ciascuno con la sua data; la skill non decide quale prevale e una domanda chiede quale testo fa fede.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `progetto` o `organizzazione` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; portatori solo se già dichiarati dall'utente o letti in un testo fornito (nessuna casella PROPOSTA).
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: caselle PROPOSTA, portatori da confermare, non verificabili o in conflitto, nessun portatore, documenti non esaminati, fonti non incollate (anche nessun testo incollato), domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO; almeno un portatore; ogni voce VERIFICATO, DICHIARATO o NON_APPLICABILE; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa registro chiuso con i testi incollati e datati: non che il coinvolgimento sia sufficiente per la call.

## Guardrail
- Punti del documento solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni una formula neutra («letto nella lettera di sostegno incollata»).
- Formule ammesse perché non concludono: in `testo_letto` e `riportato` le parole del testo come sono (anche «parteciperà al comitato»); in `influenza_dichiarata` il valore come detto («alta, come detta dall'utente»); nella nota di un dato DICHIARATO le parole dell'utente tra «…», anche con i suoi giudizi; il coinvolgimento come scritto nel testo letto («partecipazione al comitato consultivo, come scritto nella lettera»); nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («valutazione di influenza», «matrice potere/interesse»), mai un valore.
- Domande: «deve/devono» solo con un verbo di perimetro («Quale progetto deve coprire il registro dei portatori di interesse?»); le altre senza obbligo né giudizi.
- Formule rifiutate dal validatore (euristico): «influenza alta», «potere elevato», «interesse forte», «stakeholder chiave», «partner strategico»; «ha aderito», «ha confermato il sostegno», «adesione acquisita» fuori dal testo letto e dalla citazione dell'utente; persone nominate con un titolo («dott.», «sig.ra», «prof.»); numeri non presenti nel testo letto o nella citazione dell'utente; giudizi di qualità; previsioni e promesse; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; campi come `influenza`, `potere`, `matrice`, `priorita`, `peso`, `classe` (il solo campo `influenza_dichiarata` è ammesso); email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, voci lette solo in testi incollati con parole e punto, numeri solo come scritti o detti, influenza solo dichiarata o letta, caselle PROPOSTA senza contenuto, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di valutazioni attribuite, adesioni date per acquisite e persone nominate. Non verifica che il registro comprenda tutti i portatori di interesse né che i testi dicano quanto riportato.

## Fonti ufficiali di partenza
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home): accesso ai work programme e ai testi dei topic dei programmi a gestione diretta.

I portatori di interesse si leggono solo nei testi incollati dall'utente o si registrano come dichiarati; il portale è un punto di accesso.
