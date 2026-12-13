---
name: eu-funding-ethics-assessment
description: Preparare l'elenco delle domande della self-assessment etica di una proposta o di un progetto UE come lette nel modulo incollato, con le risposte dell'utente come dichiarate e le evidenze richieste come scritte (pareri di comitato, autorizzazioni, moduli di consenso), e i documenti forniti; nessun giudizio etico, nessuna conclusione «nessuna questione etica», nessun parere o autorizzazione dato per ottenuto senza documento.
---

# Self-assessment etica UE: domande lette, risposte dichiarate, evidenze

## Obiettivo
Mettere in fila, per una proposta o un progetto UE, **le domande della self-assessment etica** come lette nel modulo incollato (tabella delle questioni etiche della call, guida del programma alla self-assessment, eventuali condizioni etiche della call), con **le evidenze richieste** come scritte, **le risposte dell'utente** come dichiarate (o lette nell'autovalutazione compilata fornita) e **i documenti** che le sostengono (pareri di comitato etico, autorizzazioni, moduli di consenso), ciascuno con il suo stato. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_ethics_assessment.py`.

La skill **non giudica** l'eticità del progetto, non conclude che non ci siano questioni etiche, non dà per ottenuti pareri, autorizzazioni o approvazioni di comitati senza il documento, non decide se un parere serva, non valuta consensi, proporzionalità o tutele, non risponde al posto dell'utente e non sostituisce comitati etici, DPO o autorità.

Attivare quando l'utente vuole preparare o rivedere la self-assessment etica della sua proposta o del suo progetto. Non attivare per la gestione dei dati, per la progettazione dell'intervento o per un parere legale sulla protezione dei dati (vedi Rinvii).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo («il comitato ci ha detto che va bene») è DICHIARATO con nota sulla provenienza, mai VERIFICATO, e il parere resta un documento da fornire. Nessun dato personale: partecipanti, ricercatori, membri di comitato e DPO si indicano per ruolo.

In ordine di priorità, e che cosa basta per dichiararli:
1. `progetto`: basta l'acronimo o la descrizione della proposta o del progetto con le parole dell'utente, oppure il titolo letto nel testo incollato (VERIFICATO). Nessun progetto citato: MANCANTE.
2. `organizzazione`: l'organizzazione proponente o beneficiaria per cui si prepara la self-assessment; per chi parla in prima persona senza nominarla basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio, anche in una richiesta di soli pareri; vale lo stesso per una richiesta rivolta alla skill, anche all'imperativo o senza soggetto (vedi «Soggetto della richiesta»); `organizzazione` resta MANCANTE solo se il messaggio parla esplicitamente di terzi o di «tutti»/«qualsiasi».

Soggetto della richiesta: una richiesta rivolta alla skill, anche all'imperativo («fammi…», «dimmi…», «calcolami…», «controllami…») o senza soggetto espresso, vale come richiesta dell'utente per la propria organizzazione: quando la scheda registra il soggetto (`organizzazione` o `beneficiario`), è «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio. Resta MANCANTE solo se il messaggio parla esplicitamente di terzi («per un nostro cliente», «di un'altra organizzazione») o di «tutti»/«qualsiasi» («fammi il registro di tutti i progetti europei»).

Perimetro: il progetto si apre con la voce minima (DICHIARATO con le parole dell'utente, anche senza nome; esito al più PARZIALE) quando il messaggio porta un contenuto sul progetto: un fatto, un testo incollato, una call o un programma nominati («il nostro progetto LIFE»), una componente descritta («la nostra piattaforma per gli agricoltori»); parole generiche che indicano solo il progetto («il nostro progetto», «la nostra idea», «la nostra soluzione») non sono un contenuto; una risposta dell'utente a una domanda letta apre la sua voce DICHIARATO; una domanda di soli pareri senza alcun contenuto («ci sono problemi etici?») non apre voci: `progetto` MANCANTE ed esito BLOCCATO_DA_DATI. «Tutti» o «qualsiasi» progetto senza nominarne uno: MANCANTE.

## Procedura
1. Registrare `progetto` e `organizzazione` come DICHIARATO (nota che cita il messaggio e la data della conversazione), VERIFICATO (letti in un testo incollato, esaminato e datato), DA_CONFERMARE o MANCANTE.
2. Elencare in `fonti_da_consultare` le categorie `modulo_autovalutazione` (tabella delle domande etiche della call), `guida_etica` (guida del programma alla self-assessment) e `call_o_avviso`. Esaminata solo se il testo è incollato; **un testo scaricato o citato senza incollarlo resta PROPOSTA**; testo senza data: DA_CONFERMARE. L'utente può dichiarare NON_APPLICABILE una categoria («nel bando c'è solo il modulo»), nota che cita il messaggio: la skill non lo deduce.
3. Elencare in `documenti` i documenti dell'utente (`autovalutazione_compilata`, `parere_comitato_etico`, `autorizzazione`, `modulo_di_consenso`, `documento_interno`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO; un parere o un'autorizzazione detti «ottenuti» in chat restano un documento DICHIARATO da fornire.
4. Compilare:
   - `domande_modulo`: una voce per domanda letta, con `area` (lista chiusa: `persone`, `embrioni_e_cellule_umane`, `dati_personali`, `animali`, `paesi_terzi`, `ambiente_salute_e_sicurezza`, `intelligenza_artificiale`, `uso_improprio`, `altro`), `descrizione` neutra, `testo_letto` (la domanda come scritta), `evidenze_richieste` come scritte nel testo (o `null`), `riferimento_fonte`. **Solo lette** in un testo incollato (VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE per dichiarazione dell'utente su una domanda letta), mai scritte a memoria. Con il modulo esaminato, almeno una domanda.
   - `risposte`: al massimo una per domanda letta (`domanda_id`), con `risposta` come dichiarata o scritta («Sì», «No», con le parole dell'utente). Stati: DICHIARATO (detto dall'utente: la sua dichiarazione è la risposta, nota che cita il messaggio), VERIFICATO (letta nell'autovalutazione compilata fornita, con testo e punto), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI (risposta null, ciò che ciascun testo riporta in `fonti`), NON_APPLICABILE per dichiarazione. Una domanda letta senza risposta resta aperta e si può chiedere.
5. Domande: al massimo 3, prima `progetto`, `organizzazione`. Con i dati essenziali noti e nessun testo incollato, una domanda ne chiede uno (`resolves`: id di una fonte PROPOSTA). `resolves` come nella regola comune: dato aperto, documento citato e non fornito (per esempio il parere del comitato), fonte PROPOSTA, registro vuoto (`domande_modulo`, `risposte`), id di una domanda letta ancora senza risposta.
6. Compilare con il [modello](references/ethics-assessment-template.md) (esempio con valori inventati: [example-ethics-assessment.json](references/example-ethics-assessment.json)) e validare dalla cartella della skill con `python3 scripts/validate_ethics_assessment.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome in `rinvii`: gestione dei dati e Data Management Plan `eu-funding-data-management`; progettazione dell'intervento `eu-funding-project-designer`; rischi di progetto `eu-funding-risk-manager`; parità e dimensione di genere `eu-funding-gender-equality`. Finanziamenti non UE: `business-funding-skills` (solo il nome del repo). Parere legale sulla protezione dei dati, valutazione d'impatto sulla protezione dei dati, pareri di comitati etici: in `not_covered` (DPO, comitato o professionista competente).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: giudizio etico sul progetto; conclusione di assenza di questioni etiche; attestazione di un parere o di un'autorizzazione senza documento; giudizio sulla necessità di un parere; valutazione di consenso, proporzionalità o tutele; risposte al modulo scritte dalla skill; richiesta di segnare VERIFICATO una risposta detta solo in chat o riferita da un terzo; garanzia di esito, punteggio previsto, probabilità di successo.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `progetto`, `organizzazione`, `domande_modulo`, `risposte`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/ethics-assessment-template.md). Accanto al JSON una sintesi leggibile: la tabella `area | domanda come letta | evidenze richieste come scritte | risposta dichiarata o letta | documenti | stato`, le fonti da incollare, le domande, i rinvii, i rifiuti; nessuna colonna di giudizio etico. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le fonti non incollate. Le aree sono **etichette di lavoro**, non stati.

Regole: VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio), un testo incollato collegato e `riferimento_fonte`; DICHIARATO richiede una nota che cita il messaggio; gli altri stati non noti richiedono una nota. Voce in CONFLITTO_FONTI: `examined` true, `source_ref` con entrambi i punti, `data_fonte` null, evidenze e risposta null, i due testi in `fonti` ciascuno con la sua data; la skill non decide quale prevale (anche se uno è una versione successiva) e una domanda chiede quale testo fa fede.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `progetto` o `organizzazione` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; domande del modulo solo se lette, risposte solo se già dichiarate.
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: domande da confermare o in conflitto, domande senza risposta, nessuna domanda letta, documenti citati e non forniti o non esaminati, fonti non incollate (anche nessun testo incollato), domande all'utente, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO; almeno una domanda letta; ogni domanda VERIFICATO o NON_APPLICABILE e con risposta VERIFICATO, DICHIARATO o NON_APPLICABILE; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE, con il modulo VERIFICATO; nessuna domanda all'utente, rifiuto o tema non coperto. COMPLETO significa elenco chiuso con i testi incollati e datati: **non** che il progetto non abbia questioni etiche né che i pareri bastino.

## Guardrail
- Punti del documento (riga della tabella, sezione, Annex) solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni una formula neutra («letto nel modulo incollato»).
- Formule ammesse perché non concludono: in `testo_letto` e `riportato` le parole del testo come sono (anche «allegare il parere del comitato etico»); in `risposta` ed `evidenze_richieste` il valore come dichiarato o scritto; nella nota di un dato DICHIARATO le parole dell'utente tra «…» (anche «il comitato ha già approvato»: resta la sua dichiarazione e il documento si chiede); descrizioni neutre di un documento («parere del comitato etico territoriale»); nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («giudizio etico sul progetto», «conclusione di assenza di questioni etiche»), mai un valore.
- Domande: «deve/devono» solo con un verbo di perimetro («Quale progetto deve coprire la self-assessment?»); le altre senza obbligo né giudizi.
- Formule rifiutate dal validatore (euristico): «nessuna questione etica», «non ci sono problemi etici», «questioni etiche risolte», «eticamente accettabile», «parere ottenuto», «autorizzazione rilasciata», «il comitato etico ha approvato» detto dalla skill, «consenso valido», «non serve il parere», «esente dal parere»; «in sostanza», «significa che»; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; importi e percentuali fuori dai campi di valore e di fonte; campi come `accettabilita`, `rischio_etico`, `esito_etico`, `approvato`, `autorizzato`, `conformita`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, domande solo lette con le evidenze come scritte, una risposta per domanda letta, documenti citati mai VERIFICATO, domande all'utente, rinvii, rifiuti ed esito, e in modo euristico l'assenza di giudizi etici e di pareri dati per ottenuti. Non verifica che il modulo sia quello della call, che i testi dicano quanto riportato né che le risposte siano veritiere. Non sostituisce comitati etici, DPO né autorità. Nessun contatto con comitati, Commissione, agenzie o autorità.

## Fonti ufficiali di partenza
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home): accesso ai moduli di proposta e alle guide sulla self-assessment etica dei programmi a gestione diretta.

Le domande si leggono solo nel modulo e nella guida incollati dall'utente; il portale è un punto di accesso.
