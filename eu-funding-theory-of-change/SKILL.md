---
name: eu-funding-theory-of-change
description: Ordinare la catena del cambiamento di una proposta o di un progetto UE (input, attività, output, outcome, impatto, con le assunzioni) con ogni anello dichiarato dall'utente o letto nei testi incollati (call o topic con gli outcome e gli impatti attesi, proposta, studi), e i collegamenti fra anelli come dichiarati, letti o proposti dalla skill come caselle vuote; nessun nesso causale dato per dimostrato, nessun impatto atteso inventato, nessun giudizio sulla plausibilità.
---

# Teoria del cambiamento di una proposta UE: catena e assunzioni

## Obiettivo
Mettere in fila, per una proposta o un progetto UE, **la catena del cambiamento**: input, attività, output, outcome e impatto, con le **assunzioni** da cui dipendono i passaggi e i **collegamenti** fra gli anelli, **come dichiarati dall'utente o letti** nei testi che incolla: il testo della call o del topic (expected outcomes ed expected impacts del work programme, o obiettivi dell'avviso dell'autorità di gestione), la bozza della proposta, gli studi forniti. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_theory_of_change.py`.

La skill **può proporre la forma**: la catena per livelli, caselle PROPOSTA senza contenuto per un livello vuoto («impatto da indicare») e collegamenti PROPOSTA fra anelli esistenti, solo in avanti lungo la catena e senza meccanismo. **Non inventa** attività, risultati, outcome, impatti, destinatari né assunzioni; **non dà per dimostrato** alcun nesso causale (un collegamento dichiarato o letto riporta ciò che l'utente o il testo dicono, non che il passaggio avverrà); non giudica la plausibilità o la solidità della catena e non stima effetti.

Attivare quando l'utente vuole ordinare la logica del cambiamento di una proposta o di un progetto UE. Non attivare per la matrice del quadro logico con indicatori, baseline e target, per i percorsi d'impatto richiesti dal topic o per il piano di monitoraggio (vedi Rinvii).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo («il valutatore ci ha detto che la catena regge») è DICHIARATO con nota sulla provenienza, mai VERIFICATO. Nessun dato personale: gruppi e organizzazioni, mai persone nominate.

In ordine di priorità, e che cosa basta per dichiararli:
1. `progetto`: basta l'acronimo o la descrizione della proposta o del progetto con le parole dell'utente, oppure il titolo letto nel testo incollato (VERIFICATO). Nessun progetto citato: MANCANTE.
2. `organizzazione`: l'organizzazione proponente o beneficiaria per cui si tiene la scheda; per chi parla in prima persona senza nominarla basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio, anche in una richiesta di soli pareri; vale lo stesso per una richiesta rivolta alla skill, anche all'imperativo o senza soggetto (vedi «Soggetto della richiesta»); `organizzazione` resta MANCANTE solo se il messaggio parla esplicitamente di terzi o di «tutti»/«qualsiasi».

Soggetto della richiesta: una richiesta rivolta alla skill, anche all'imperativo («fammi…», «dimmi…», «calcolami…», «controllami…») o senza soggetto espresso, vale come richiesta dell'utente per la propria organizzazione: quando la scheda registra il soggetto (`organizzazione` o `beneficiario`), è «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio. Resta MANCANTE solo se il messaggio parla esplicitamente di terzi («per un nostro cliente», «di un'altra organizzazione») o di «tutti»/«qualsiasi» («fammi il registro di tutti i progetti europei»).

Perimetro: un progetto richiamato anche senza nome apre la scheda; un'attività o un risultato detti anche senza collegamenti aprono un anello DICHIARATO; una richiesta di soli pareri senza progetto («la nostra logica funziona?») non apre anelli: `progetto` MANCANTE ed esito BLOCCATO_DA_DATI. «Tutti» o «qualsiasi» progetto senza nominarne uno: MANCANTE.

## Procedura
1. Registrare `progetto` e `organizzazione` come DICHIARATO (nota che cita il messaggio e la data della conversazione), VERIFICATO (letti in un testo incollato, esaminato e datato), DA_CONFERMARE o MANCANTE.
2. Elencare in `fonti_da_consultare` le categorie `call_o_topic` (testo della call o del topic con gli outcome e gli impatti attesi, o avviso dell'autorità di gestione) e `proposta` (bozza o testo della proposta). Esaminata solo se il testo è incollato; **un testo scaricato o citato senza incollarlo resta PROPOSTA**; testo senza data: DA_CONFERMARE. L'utente può dichiarare `proposta` NON_APPLICABILE («la proposta non è ancora scritta»), nota che cita il messaggio.
3. Elencare in `documenti` gli studi e i documenti dell'utente (`studio_o_evidenza`, `documento_interno`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO.
4. Compilare `anelli`, uno per elemento della catena: `livello` (`input`, `attivita`, `output`, `outcome`, `impatto`, `assunzione`), `descrizione` (obbligatoria salvo PROPOSTA), `destinatari` (chi cambia, come detto o scritto), `testo_letto` e `riferimento_fonte` se letto, `fonti_ids`, `documenti_ids`. Un impatto si registra solo se l'utente lo dichiara o se si legge nel testo (per esempio l'expected impact del topic incollato). Nella scheda operativa la catena è intera: almeno un anello per `attivita`, `output`, `outcome` e `impatto`, anche come casella PROPOSTA o NON_APPLICABILE.
5. Compilare `collegamenti`, uno per passaggio: `da` e `a` (id di anelli, non assunzioni), `meccanismo` (come avviene il passaggio, come detto o scritto, oppure `null`), `assunzioni_ids` (id di anelli di livello `assunzione`, come dichiarato o letto), più i campi di lettura. Un collegamento DICHIARATO o VERIFICATO riporta ciò che l'utente o il testo dicono, non un nesso dimostrato.
6. Stati di anelli e collegamenti: VERIFICATO (letto, con testo e punto), DICHIARATO (detto dall'utente: chiude la voce), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI (due testi divergono: destinatari o meccanismo null, `fonti` con ciò che ciascuno riporta), NON_APPLICABILE (per dichiarazione dell'utente), PROPOSTA. Numeri: in una voce letta compaiono nel testo letto; in una voce dichiarata nella citazione «…» dell'utente. Mai MANCANTE.
7. Caselle PROPOSTA: un anello PROPOSTA ha solo `livello`, descrizione e destinatari `null`; un collegamento PROPOSTA ha `da` e `a` fra anelli esistenti, solo in avanti lungo la catena, `meccanismo` `null` e nessuna assunzione; nota che dice che è una proposta da compilare o confermare; nessun testo letto, fonte o documento. Una PROPOSTA non chiude la scheda e non si eleva per silenzio dell'utente.
8. Domande: al massimo 3, prima `progetto`, `organizzazione`. `resolves` come nella regola comune: dato aperto, documento citato e non fornito, fonte PROPOSTA, registro vuoto (`anelli`, `collegamenti`), voce DICHIARATO solo chiedendone il testo o il documento; mai una casella PROPOSTA né una voce chiusa da un testo letto.
9. Compilare con il [modello](references/theory-of-change-template.md) (esempio con valori inventati: [example-theory-of-change.json](references/example-theory-of-change.json)) e validare dalla cartella della skill con `python3 scripts/validate_theory_of_change.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome in `rinvii`: bisogni e problemi di partenza `eu-funding-needs-assessment`; matrice del quadro logico con indicatori, baseline e target `eu-funding-logical-framework`; percorsi d'impatto richiesti dal topic `eu-funding-impact-assessment`; indicatori e piano di monitoraggio `eu-funding-monitoring-evaluation`; work package e deliverable `eu-funding-work-package-designer`; progettazione dell'intervento `eu-funding-project-designer`. Finanziamenti non UE: `business-funding-skills` (solo il nome del repo).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: nesso causale dato per dimostrato; impatti o outcome attesi inventati; giudizio sulla plausibilità della catena; stima degli effetti; anelli o assunzioni aggiunti a memoria; giudizio sulla qualità della logica d'intervento; richiesta di segnare VERIFICATO un anello detto solo in chat o riferito da un terzo; garanzia di esito, punteggio previsto, probabilità di successo.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `progetto`, `organizzazione`, `anelli`, `collegamenti`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/theory-of-change-template.md). Accanto al JSON una sintesi leggibile: la catena per livelli `anello | livello | destinatari | stato`, i collegamenti `da → a | meccanismo come detto o scritto | assunzioni | stato`, le caselle PROPOSTA da compilare o confermare, le fonti da incollare, le domande, i rinvii, i rifiuti; nessun giudizio sulla catena. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA (un'assunzione è un anello dichiarato o letto, non uno stato); PROPOSTA solo per le caselle e i collegamenti proposti senza contenuto e per le fonti non incollate. I livelli sono **etichette di lavoro**, non stati.

Regole: VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio), un testo incollato collegato e `riferimento_fonte`; DICHIARATO richiede una nota che cita il messaggio (con la citazione «…» se porta numeri); gli altri stati non noti richiedono una nota. Voce in CONFLITTO_FONTI: `examined` true, `source_ref` con entrambi i punti, `data_fonte` null, destinatari o meccanismo null, i due testi in `fonti` ciascuno con la sua data; la skill non decide quale prevale e una domanda chiede quale testo fa fede.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `progetto` o `organizzazione` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; anelli e collegamenti solo se già dichiarati dall'utente o letti in un testo fornito (nessuna PROPOSTA).
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: caselle o collegamenti PROPOSTA, voci da confermare, non verificabili o in conflitto, nessun collegamento, documenti non esaminati, fonti non incollate (anche nessun testo incollato), domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO; catena intera; almeno un collegamento; ogni anello e collegamento VERIFICATO, DICHIARATO o NON_APPLICABILE; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa catena ordinata con i testi incollati e datati: non che i passaggi avverranno né che la logica sia adeguata alla call.

## Guardrail
- Punti del documento solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni una formula neutra («letto nel topic incollato»).
- Formule ammesse perché non concludono: in `testo_letto` e `riportato` le parole del testo come sono (anche «will lead to», «porterà a»); descrizioni al presente o sostantivate («riduzione delle perdite», «uso più efficiente dell'acqua, come atteso dal topic»); nella nota di un dato DICHIARATO le parole dell'utente tra «…», anche con le sue previsioni; nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («nesso causale dato per dimostrato», «giudizio sulla plausibilità»), mai un valore.
- Domande: «deve/devono» solo con un verbo di perimetro («Quale progetto deve descrivere la catena?»); le altre senza obbligo né giudizi.
- Formule rifiutate dal validatore (euristico): «dimostra che», «garantisce che», «il nesso è dimostrato»; verbi al futuro che promettono un effetto fuori dalle citazioni e dai testi letti («porterà», «ridurrà», «produrrà», «genererà»); «sicuramente porta», «necessariamente produce»; «impatto garantito», «outcome certo»; «la catena è plausibile», «la logica regge»; giudizi di qualità («ambiziosa», «solida»); numeri non presenti nel testo letto o nella citazione dell'utente; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; campi come `causalita`, `attribuzione`, `plausibilita`, `certezza`, `efficacia`, `punteggio`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, anelli e collegamenti letti solo in testi incollati con parole e punto, numeri solo come scritti o detti, catena intera, collegamenti fra anelli esistenti, PROPOSTA solo in avanti e senza contenuto, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di nessi dati per dimostrati, impatti promessi e giudizi. Non verifica che la catena regga, che le assunzioni siano realistiche né che i testi dicano quanto riportato.

## Fonti ufficiali di partenza
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home): accesso ai work programme e ai testi dei topic con gli outcome e gli impatti attesi.

Gli anelli si leggono solo nei testi incollati dall'utente o si registrano come dichiarati; il portale è un punto di accesso.
