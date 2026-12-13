---
name: eu-funding-needs-assessment
description: Tenere il registro dei problemi, delle cause, degli effetti e dei bisogni di una proposta o di un progetto UE come dichiarati dall'utente o letti nei testi incollati (call o topic, proposta, studi, statistiche e indagini forniti con data e fonte), con gruppo interessato, territorio ed evidenza come detti o scritti; la skill può proporre caselle vuote della struttura, mai dati di contesto a memoria (statistiche, tassi, popolazioni) né una gerarchia di priorità decisa da lei.
---

# Bisogni e problemi di una proposta UE: registro

## Obiettivo
Mettere in fila, per una proposta o un progetto UE, **i problemi, le loro cause ed effetti e i bisogni** a cui l'intervento risponde, con il gruppo interessato, il territorio e l'evidenza, **come dichiarati dall'utente o letti** nei testi che incolla: il testo della call o del topic (l'ambito e le sfide del work programme, o l'avviso dell'autorità di gestione nei fondi a gestione concorrente), la bozza della proposta, gli studi, le statistiche e le indagini forniti con la loro data. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_needs_assessment.py`.

La skill **può proporre la forma**: il tipo di voce (problema, causa, effetto, bisogno), i collegamenti fra le voci (albero dei problemi) e caselle PROPOSTA senza contenuto («causa da indicare per il problema b2»). **Non inventa** problemi, gruppi, territori, evidenze, dati di contesto (statistiche, tassi, popolazioni, serie storiche) né fonti; non calcola gap né confronti con benchmark; **non decide le priorità**: una priorità si registra solo se l'utente la dichiara, con le sue parole citate, o se è scritta nel testo letto.

Attivare quando l'utente vuole ordinare i bisogni e i problemi da cui parte una proposta o un progetto UE. Non attivare per cercare la call, per costruire la catena dei risultati, per mappare i portatori di interesse o per scrivere la sezione della proposta (vedi Rinvii).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo («il Comune ci ha detto che i pozzi sono in crisi») è DICHIARATO con nota sulla provenienza, mai VERIFICATO. Nessun dato personale: gruppi e organizzazioni, mai persone nominate.

In ordine di priorità, e che cosa basta per dichiararli:
1. `progetto`: basta l'acronimo o la descrizione della proposta o del progetto con le parole dell'utente, oppure il titolo letto nel testo incollato (VERIFICATO). Nessun progetto citato: MANCANTE.
2. `organizzazione`: l'organizzazione proponente o beneficiaria per cui si tiene il registro; per chi parla in prima persona senza nominarla basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio, anche in una richiesta di soli pareri; vale lo stesso per una richiesta rivolta alla skill, anche all'imperativo o senza soggetto (vedi «Soggetto della richiesta»); `organizzazione` resta MANCANTE solo se il messaggio parla esplicitamente di terzi o di «tutti»/«qualsiasi».

Soggetto della richiesta: una richiesta rivolta alla skill, anche all'imperativo («fammi…», «dimmi…», «calcolami…», «controllami…») o senza soggetto espresso, vale come richiesta dell'utente per la propria organizzazione: quando la scheda registra il soggetto (`organizzazione` o `beneficiario`), è «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio. Resta MANCANTE solo se il messaggio parla esplicitamente di terzi («per un nostro cliente», «di un'altra organizzazione») o di «tutti»/«qualsiasi» («fammi il registro di tutti i progetti europei»).

Perimetro: un progetto richiamato anche senza nome («la nostra proposta sull'acqua») apre la scheda; un problema specifico detto anche senza evidenza apre una voce DICHIARATO; una richiesta di soli pareri senza progetto («quali bisogni sono più finanziabili?») non apre voci: `progetto` MANCANTE ed esito BLOCCATO_DA_DATI. «Tutti» o «qualsiasi» progetto senza nominarne uno: MANCANTE.

## Procedura
1. Registrare `progetto` e `organizzazione` come DICHIARATO (nota che cita il messaggio e la data della conversazione), VERIFICATO (letti in un testo incollato, esaminato e datato), DA_CONFERMARE o MANCANTE.
2. Elencare in `fonti_da_consultare` le categorie `call_o_topic` (testo della call o del topic, o avviso dell'autorità di gestione) e `proposta` (bozza o testo della proposta, sezione sul contesto). Esaminata solo se il testo è incollato; **un testo scaricato o citato senza incollarlo resta PROPOSTA**; testo senza data: DA_CONFERMARE. L'utente può dichiarare `proposta` NON_APPLICABILE («la proposta non è ancora scritta»), nota che cita il messaggio.
3. Elencare in `documenti` gli studi e i dati dell'utente (`studio_o_analisi`, `statistica`, `consultazione_o_indagine`, `documento_interno`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO; fornito senza data: al massimo DA_CONFERMARE. Una statistica vale come evidenza solo se incollata con la sua data e la sua fonte.
4. Compilare `bisogni`, una voce per problema, causa, effetto o bisogno: `tipo`, `descrizione` (obbligatoria salvo PROPOSTA), `gruppo_interessato`, `territorio`, `evidenza` (ciò che lo studio, la statistica o l'utente dice, come detto o scritto), `priorita_dichiarata` (solo come dichiarata dall'utente, con le sue parole citate tra «…» nella nota, o come scritta nel testo letto: la prima parola del valore compare nella citazione o nel testo letto; altrimenti `null`), `collegata_a` (id di altre voci: la causa e l'effetto collegati al problema), `testo_letto` e `riferimento_fonte` se letta, `fonti_ids`, `documenti_ids`. Numeri: in una voce letta compaiono nel testo letto; in una voce dichiarata compaiono nella citazione «…» dell'utente nella nota. Stati: VERIFICATO (letta, con testo e punto), DICHIARATO (detta dall'utente: la sua dichiarazione è la fonte della voce), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI (due testi divergono: gruppo, territorio, evidenza e priorità null, `fonti` con ciò che ciascuno riporta), NON_APPLICABILE (per dichiarazione dell'utente), PROPOSTA (casella vuota della skill). Mai MANCANTE: la skill non apre bisogni attesi.
5. Caselle PROPOSTA: solo `tipo` e `collegata_a`, tutti i contenuti `null`, nota che dice che è una casella proposta da compilare o confermare; nessun testo letto, fonte o documento collegato. Una PROPOSTA non chiude la scheda e non si eleva per silenzio dell'utente.
6. Domande: al massimo 3, prima `progetto`, `organizzazione`. `resolves` come nella regola comune: dato aperto, documento citato e non fornito, fonte PROPOSTA, registro vuoto (`bisogni`), voce DICHIARATO solo chiedendone il testo o il documento («Può incollare lo studio sulle perdite della rete?»); mai una casella PROPOSTA né una voce chiusa da un testo letto. Un registro di sole voci dichiarate non richiede di incollare testi, ma con fonti non incollate la scheda resta PARZIALE.
7. Compilare con il [modello](references/needs-assessment-template.md) (esempio con valori inventati: [example-needs-assessment.json](references/example-needs-assessment.json)) e validare dalla cartella della skill con `python3 scripts/validate_needs_assessment.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome in `rinvii`: call non individuata `eu-funding-call-finder`; portatori di interesse `eu-funding-stakeholder-analysis`; catena dal bisogno all'impatto `eu-funding-theory-of-change`; progettazione dell'intervento `eu-funding-project-designer`; quadro logico con indicatori `eu-funding-logical-framework`; testo della sezione della proposta `eu-funding-proposal-drafter`. Finanziamenti non UE: `business-funding-skills` (solo il nome del repo).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: dati di contesto a memoria (statistiche, tassi, popolazioni); calcolo di gap o confronto con benchmark non letti; gerarchia di priorità decisa dalla skill; bisogni aggiunti a memoria; giudizio sulla qualità dell'analisi; richiesta di segnare VERIFICATO un bisogno detto solo in chat o riferito da un terzo; garanzia di esito, punteggio previsto, probabilità di successo.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `progetto`, `organizzazione`, `bisogni`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/needs-assessment-template.md). Accanto al JSON una sintesi leggibile: la tabella `voce | tipo | gruppo e territorio | evidenza come detta o scritta | collegata a | stato`, le caselle PROPOSTA da compilare, le fonti da incollare, le domande, i rinvii, i rifiuti; nessuna colonna di priorità decisa dalla skill né di gap calcolato. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le caselle vuote della struttura e per le fonti non incollate. I tipi di voce sono **etichette di lavoro**, non stati.

Regole: VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio), un testo incollato collegato e `riferimento_fonte`; DICHIARATO richiede una nota che cita il messaggio (con la citazione «…» se porta numeri o una priorità); gli altri stati non noti richiedono una nota. Voce in CONFLITTO_FONTI: `examined` true, `source_ref` con entrambi i punti, `data_fonte` null, gruppo, territorio, evidenza e priorità null, i due testi in `fonti` ciascuno con la sua data; la skill non decide quale prevale (anche per uno studio più recente) e una domanda chiede quale testo fa fede.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `progetto` o `organizzazione` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; voci solo se già dichiarate dall'utente o lette in un testo fornito (nessuna casella PROPOSTA).
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: caselle PROPOSTA, voci da confermare, non verificabili o in conflitto, nessuna voce, documenti non esaminati, fonti non incollate (anche nessun testo incollato), domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO; almeno una voce; ogni voce VERIFICATO, DICHIARATO o NON_APPLICABILE; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa registro chiuso con i testi incollati e datati: non che l'analisi dei bisogni sia adeguata alla call.

## Guardrail
- Punti del documento solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni una formula neutra («letto nello studio incollato»).
- Formule ammesse perché non concludono: in `testo_letto` e `riportato` le parole del testo come sono (anche numeri e percentuali); in `evidenza` il dato come scritto o detto, con i numeri presenti nel testo letto o nella citazione dell'utente; in `priorita_dichiarata` il valore come detto («la prima, come detta dall'utente»); nella nota di un dato DICHIARATO le parole dell'utente tra «…», anche con numeri e giudizi («per noi è la prima priorità»); nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («gerarchia di priorità», «dati di contesto a memoria»), mai un valore.
- Domande: «deve/devono» solo con un verbo di perimetro («Quale progetto deve coprire il registro dei bisogni?»); le altre senza obbligo né giudizi.
- Formule rifiutate dal validatore (euristico): «bisogno prioritario», «problema più urgente», «priorità alta», «più grave»; «secondo i dati disponibili», «i dati Eurostat indicano» senza testo incollato; numeri non presenti nel testo letto o nella citazione dell'utente; giudizi di qualità («analisi solida», «è eccellente»); nessi dati per dimostrati («dimostra che»); previsioni e promesse; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; campi come `priorita`, `gravita`, `urgenza`, `gap_calcolato`, `benchmark`, `punteggio` (il solo campo `priorita_dichiarata` è ammesso); email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, voci lette solo in testi incollati con parole e punto, numeri solo come scritti o detti, priorità solo dichiarate o lette, caselle PROPOSTA senza contenuto, collegamenti, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di priorità decise dalla skill, dati a memoria e giudizi. Non verifica che il registro comprenda tutti i bisogni, che le statistiche siano corrette né che i testi dicano quanto riportato.

## Fonti ufficiali di partenza
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home): accesso ai work programme e ai testi dei topic dei programmi a gestione diretta.
- [Eurostat](https://ec.europa.eu/eurostat/): punto di accesso alle statistiche europee; un dato vale come evidenza solo se l'utente ne incolla il testo con la data.

I bisogni si leggono solo nei testi incollati dall'utente o si registrano come dichiarati; i portali sono punti di accesso.
