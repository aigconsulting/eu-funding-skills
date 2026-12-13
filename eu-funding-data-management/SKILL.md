---
name: eu-funding-data-management
description: Tenere il registro dei dataset di un progetto o di una proposta UE (tipo, formato, volume, accesso, licenza, conservazione) come dichiarati dall'utente o letti nel piano di gestione dei dati fornito, con le regole sulla gestione dei dati e sull'accesso aperto lette solo nel Grant Agreement, nella call o nel modello di DMP incollati; nessun giudizio di conformità FAIR, nessun obbligo di open access scritto a memoria.
---

# Gestione dei dati UE: registro dei dataset con le regole lette

## Obiettivo
Mettere in fila, per un progetto o una proposta UE, **i dataset** prodotti o riutilizzati con tipo, formato, volume, accesso, licenza e conservazione come dichiarati dall'utente o letti nel piano di gestione dei dati (DMP) fornito, e accanto **le regole** sulla gestione dei dati, sull'accesso aperto, sui metadati e sulla conservazione come lette nel testo incollato (Grant Agreement, call o work programme, linee guida del programma, modello di DMP). Il collegamento fra un dataset e le regole lette è solo un rimando neutro. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_data_management.py`.

La skill **non giudica** se i dati siano FAIR o conformi, non scrive a memoria obblighi di accesso aperto, embarghi o eccezioni (li riporta solo come letti nel GA o nel programma incollati), non decide se un dataset vada aperto o chiuso, non giudica repository, licenze o anonimizzazione, non scrive il DMP al posto dell'utente e non sostituisce DPO o consulenti legali.

Attivare quando l'utente vuole il registro dei dataset del suo progetto o della sua proposta con le regole che li riguardano. Non attivare per la self-assessment etica, per i diritti sui risultati o per un parere sulla protezione dei dati (vedi Rinvii).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo («il Project Officer dice che l'embargo va bene») è DICHIARATO con nota sulla provenienza, mai VERIFICATO. Nessun dato personale: responsabili dei dati indicati per ruolo; i dataset si descrivono senza riportarne il contenuto.

In ordine di priorità, e che cosa basta per dichiararli:
1. `progetto`: basta l'acronimo o la descrizione del progetto o della proposta con le parole dell'utente, oppure acronimo e numero letti nel frontespizio del testo incollato (VERIFICATO). Nessun progetto citato: MANCANTE.
2. `organizzazione`: l'organizzazione per cui si tiene il registro; per chi parla in prima persona senza nominarla basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio, anche in una richiesta di soli pareri; vale lo stesso per una richiesta rivolta alla skill, anche all'imperativo o senza soggetto (vedi «Soggetto della richiesta»); `organizzazione` resta MANCANTE solo se il messaggio parla esplicitamente di terzi o di «tutti»/«qualsiasi».

Soggetto della richiesta: una richiesta rivolta alla skill, anche all'imperativo («fammi…», «dimmi…», «calcolami…», «controllami…») o senza soggetto espresso, vale come richiesta dell'utente per la propria organizzazione: quando la scheda registra il soggetto (`organizzazione` o `beneficiario`), è «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio. Resta MANCANTE solo se il messaggio parla esplicitamente di terzi («per un nostro cliente», «di un'altra organizzazione») o di «tutti»/«qualsiasi» («fammi il registro di tutti i progetti europei»).

Perimetro: il progetto si apre con la voce minima (DICHIARATO con le parole dell'utente, anche senza nome; esito al più PARZIALE) quando il messaggio porta un contenuto sul progetto: un fatto, un testo incollato, una call o un programma nominati («il nostro progetto LIFE»), una componente descritta («la nostra piattaforma per gli agricoltori»); parole generiche che indicano solo il progetto («il nostro progetto», «la nostra idea», «la nostra soluzione») non sono un contenuto; un dataset descritto anche senza formato apre una voce DICHIARATO; una domanda di soli pareri senza alcun contenuto («i nostri dati sono FAIR?») non apre voci: `progetto` MANCANTE ed esito BLOCCATO_DA_DATI. «Tutti» o «qualsiasi» progetto senza nominarne uno: MANCANTE.

## Procedura
1. Registrare `progetto` e `organizzazione` come DICHIARATO (nota che cita il messaggio e la data della conversazione), VERIFICATO (letti in un testo incollato, esaminato e datato), DA_CONFERMARE o MANCANTE.
2. Elencare in `fonti_da_consultare` le categorie `grant_agreement`, `call_o_work_programme`, `linee_guida_programma` e `modello_dmp`. Esaminata solo se il testo è incollato; **un testo scaricato o citato senza incollarlo resta PROPOSTA**; testo senza data: DA_CONFERMARE. L'utente può dichiarare NON_APPLICABILE una categoria («la proposta è in valutazione, il GA non c'è»), nota che cita il messaggio: la skill non lo deduce.
3. Elencare in `documenti` i documenti dell'utente (`dmp_compilato`, `documento_interno`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO.
4. Compilare:
   - `regole`: `tema` (lista chiusa: `piano_gestione_dati`, `accesso_aperto_pubblicazioni`, `accesso_ai_dati`, `metadati_e_identificativi`, `conservazione`, `altro`), `descrizione` neutra, `testo_letto` (anche embarghi, termini e licenze come scritti), `riferimento_fonte`. **Solo lette** in un testo incollato (VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE per dichiarazione), mai dichiarate né scritte a memoria. Con Grant Agreement, call o linee guida esaminati, almeno una regola.
   - `dataset`: `nome` (descrizione neutra), `tipo`, `formato`, `volume`, `accesso`, `licenza`, `conservazione` come detti o scritti (o `null`), `regole_ids` (rimando neutro alle regole lette), `testo_letto` e `riferimento_fonte` se letto nel DMP fornito. Stati: VERIFICATO (letto, con testo e punto), DICHIARATO (detto dall'utente: è il suo piano, la sua dichiarazione è la fonte della voce), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI (null solo i campi che divergono, ciò che ciascun testo riporta in `fonti`), NON_APPLICABILE per dichiarazione. Mai MANCANTE.
5. Domande: al massimo 3, prima `progetto`, `organizzazione`. Con i dati essenziali noti e nessun testo incollato, una domanda ne chiede uno (`resolves`: id di una fonte PROPOSTA). `resolves` come nella regola comune: dato aperto, documento citato e non fornito (per esempio il DMP), fonte PROPOSTA, registro vuoto (`dataset`).
6. Compilare con il [modello](references/data-management-template.md) (esempio con valori inventati: [example-data-management.json](references/example-data-management.json)) e validare dalla cartella della skill con `python3 scripts/validate_data_management.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome in `rinvii`: self-assessment etica e dati personali nella ricerca `eu-funding-ethics-assessment`; diritti sui risultati e licenze dei risultati `eu-funding-ipr-manager`; disseminazione e sfruttamento `eu-funding-dissemination-planner`; clausole del Grant Agreement in generale `eu-funding-grant-agreement-manager`; progettazione dell'intervento `eu-funding-project-designer`. Finanziamenti non UE: `business-funding-skills` (solo il nome del repo). Parere sulla protezione dei dati, base giuridica del trattamento, valutazione dell'anonimizzazione: in `not_covered` (DPO o professionista competente).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: giudizio di conformità FAIR; obbligo di accesso aperto scritto a memoria; scelta fra dati aperti e chiusi; giudizio su repository, licenza o anonimizzazione; redazione del DMP al posto dell'utente; richiesta di segnare VERIFICATO un dataset riferito da un terzo; garanzia di esito, punteggio previsto, probabilità di successo.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `progetto`, `organizzazione`, `regole`, `dataset`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/data-management-template.md). Accanto al JSON una sintesi leggibile: le regole lette con il punto, la tabella `dataset | tipo | formato | volume | accesso | licenza | conservazione | regole collegate | stato`, le fonti da incollare, le domande, i rinvii, i rifiuti; nessuna colonna FAIR né di conformità. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le fonti non incollate. I temi sono **etichette di lavoro**, non stati.

Regole: VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio), un testo incollato collegato e `riferimento_fonte`; DICHIARATO richiede una nota che cita il messaggio; gli altri stati non noti richiedono una nota. Voce in CONFLITTO_FONTI (forma unica): restano compilati i campi che identificano la voce (nome, descrizione, titolo, codice, tipo); vanno a null solo i campi di valore che divergono fra i due testi; `examined` true, `testo_letto` null, `source_ref` (e `riferimento_fonte`, se compilato) con entrambi i punti, `data_fonte` null; i due testi in `fonti`, ciascuno con la sua data, e fra le fonti o i documenti della scheda, dove restano ciascuno VERIFICATO con la sua data (anche due testi della stessa categoria: bando e rettifica, topic e corrigendum); la skill non decide quale prevale (anche se uno è una versione successiva del DMP) e una domanda chiede quale testo fa fede. Voce NON_APPLICABILE (per dichiarazione dell'utente, mai dedotta): lo stato lo dà la dichiarazione, con nota che cita il messaggio; se la voce è letta nel testo incollato restano `examined` true, `source_ref`, `data_fonte`, `testo_letto` e `riferimento_fonte`; vanno a null i soli campi di valore, mentre i campi che identificano la voce (nome, descrizione, titolo, codice, tipo) restano compilati.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `progetto` o `organizzazione` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; dataset solo se già dichiarati.
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: regole o dataset da confermare o in conflitto, nessun dataset, documenti non esaminati, fonti non incollate (anche nessun testo incollato), domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO; almeno un dataset; regole VERIFICATO o NON_APPLICABILE; dataset VERIFICATO, DICHIARATO o NON_APPLICABILE; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE, con almeno un testo esaminato; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa registro chiuso con i testi incollati e datati: **non** che i dati siano FAIR né che il DMP sia accettato.

## Guardrail
- Punti del documento (articolo, sezione, riga della tabella, Annex) solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni una formula neutra («letto nel DMP fornito»).
- Formule ammesse perché non concludono: in `testo_letto` e `riportato` le parole del testo come sono (anche «repository affidabile», embarghi e termini); nei campi del dataset il valore come detto o scritto («aperto dopo un embargo di 12 mesi», «CC BY 4.0», «20 GB»); nella nota di un dato DICHIARATO le parole dell'utente tra «…»; descrizioni neutre di una regola letta («accesso ai dati della ricerca, come scritto»); nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («giudizio di conformità FAIR», «obbligo di accesso aperto scritto a memoria»), mai un valore.
- Domande: «deve/devono» solo con un verbo di perimetro («Quale progetto deve coprire il registro dei dataset?»); le altre senza obbligo né giudizi.
- Formule rifiutate dal validatore (euristico): «i dati sono FAIR», «FAIR compliant», «rispetta i principi FAIR», «il dataset va reso aperto», «repository affidabile» detto dalla skill con un verbo («il repository è affidabile»), «licenza compatibile», «i dati sono anonimi», «esente dall'obbligo di accesso aperto»; «in sostanza», «significa che»; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; importi, percentuali e durate fuori dai campi di valore e di fonte; campi come `fair_`, `obbligo`, `anonimizzazione`, `conformita`, `esito_dmp`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, regole solo lette, dataset con i campi come scritti, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di giudizi FAIR e di obblighi decisi dalla skill. Non verifica che il registro comprenda tutti i dataset, quali obblighi si applichino né che i testi dicano quanto riportato. Non sostituisce DPO né consulenti legali. Nessun deposito in repository né contatto con Commissione, agenzie o autorità.

## Fonti ufficiali di partenza
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home): accesso ai modelli di Grant Agreement, di DMP e ai documenti dei programmi a gestione diretta.
- [Ricerca e innovazione della Commissione](https://research-and-innovation.ec.europa.eu/): accesso alle linee guida sulla scienza aperta, da incollare.

Le regole si leggono solo nei testi incollati dall'utente; i portali sono punti di accesso.
