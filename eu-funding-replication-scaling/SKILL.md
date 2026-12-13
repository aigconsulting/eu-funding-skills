---
name: eu-funding-replication-scaling
description: Registro delle condizioni di replicabilità e trasferibilità dei risultati di un progetto UE (requisiti tecnici e normativi, capacità, risorse, adattamenti, dipendenze) come dichiarate dall'utente o lette nei testi incollati, con caselle PROPOSTA vuote per tipo, e dei contesti target solo come dichiarati o letti, con la modalità (replicazione, trasferimento, aumento di scala) come detta. Nessuna previsione di diffusione, nessun potenziale di scala stimato, nessun giudizio di replicabilità.
---

# Replicabilità e trasferibilità dei risultati UE: condizioni e contesti target

## Obiettivo
Mettere in fila, per una proposta o un progetto UE, **le condizioni** da cui dipende la replicazione, il trasferimento o l'aumento di scala dei risultati (requisiti tecnici e normativi, capacità organizzative, risorse, adattamenti necessari, dipendenze) e **i contesti target** (territori, organizzazioni, settori) in cui l'utente vuole replicare o trasferire, **come dichiarati dall'utente o letti** nei testi che incolla: il topic o la call, la proposta, il rapporto del pilota, le lettere di interesse o gli accordi. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_replication_scaling.py`.

La skill propone solo la struttura: caselle PROPOSTA vuote per tipo di condizione da compilare. **Non** sceglie contesti target, **non** prevede adozione o diffusione, **non** stima potenziali di scala, numero di utenti, siti o mercati raggiungibili, **non** proietta linearmente i risultati del pilota e **non** dice che una soluzione sia replicabile, trasferibile o scalabile.

Attivare quando l'utente vuole documentare le condizioni e i contesti di replicazione dei risultati del proprio progetto. Non attivare per la sostenibilità dopo il finanziamento, per il modello di sfruttamento o per la disseminazione (vedi Rinvii).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo («l'altro consorzio ci ha detto che è interessato») è DICHIARATO con nota sulla provenienza, mai VERIFICATO (serve la lettera incollata). Nessun dato personale: persone per ruolo, enti come organizzazioni.

In ordine di priorità, e che cosa basta per dichiararli:
1. `progetto`: basta l'acronimo o la descrizione della proposta o del progetto con le parole dell'utente, oppure il titolo letto nel testo incollato (VERIFICATO). Nessun progetto citato: MANCANTE.
2. `organizzazione`: l'organizzazione proponente o beneficiaria; per chi parla in prima persona senza nominarla basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio, anche in una richiesta di soli pareri; vale lo stesso per una richiesta rivolta alla skill, anche all'imperativo o senza soggetto (vedi «Soggetto della richiesta»); `organizzazione` resta MANCANTE solo se il messaggio parla esplicitamente di terzi o di «tutti»/«qualsiasi».

Soggetto della richiesta: una richiesta rivolta alla skill, anche all'imperativo («fammi…», «dimmi…», «calcolami…», «controllami…») o senza soggetto espresso, vale come richiesta dell'utente per la propria organizzazione: quando la scheda registra il soggetto (`organizzazione` o `beneficiario`), è «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio. Resta MANCANTE solo se il messaggio parla esplicitamente di terzi («per un nostro cliente», «di un'altra organizzazione») o di «tutti»/«qualsiasi» («fammi il registro di tutti i progetti europei»).

Perimetro: il progetto si apre con la voce minima (DICHIARATO con le parole dell'utente, anche senza nome; esito al più PARZIALE) quando il messaggio porta un contenuto sul progetto: un fatto, un testo incollato, una call o un programma nominati («il nostro progetto LIFE»), una componente descritta («la nostra piattaforma per gli agricoltori»); parole generiche che indicano solo il progetto («il nostro progetto», «la nostra idea», «la nostra soluzione») non sono un contenuto; un contesto o una condizione detti dall'utente aprono una voce DICHIARATO; una domanda di soli pareri senza alcun contenuto («la nostra soluzione è replicabile?») non apre voci: `progetto` MANCANTE ed esito BLOCCATO_DA_DATI. «Tutta Europa» o «qualsiasi territorio» senza nominarne uno: nessun contesto target, domanda.

## Procedura
1. Registrare `progetto` e `organizzazione` come DICHIARATO (nota che cita il messaggio e la data della conversazione), VERIFICATO (letti in un testo incollato, esaminato e datato), DA_CONFERMARE o MANCANTE.
2. Elencare in `fonti_da_consultare` le categorie `call_o_topic` (call o topic con le richieste sulla replicazione) e `proposta`. Esaminata solo se il testo è incollato; **un testo scaricato o citato senza incollarlo resta PROPOSTA**; testo senza data: DA_CONFERMARE. L'utente può dichiarare NON_APPLICABILE una categoria («la proposta non è ancora scritta»), nota che cita il messaggio: la skill non lo deduce.
3. Elencare in `documenti` i documenti dell'utente (`rapporto_pilota`, `studio_o_evidenza`, `accordo_o_lettera_di_interesse`, `documento_interno`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO.
4. Compilare `condizioni`: `tipo` (`requisito_tecnico`, `requisito_normativo`, `capacita_organizzativa`, `risorse`, `adattamento_necessario`, `dipendenza`, `altro`), `descrizione` come detta o scritta, `testo_letto` e `riferimento_fonte` se letta. Numeri: in una condizione letta compaiono nel testo letto, in una dichiarata nella citazione «…» dell'utente. Stati: VERIFICATO, DICHIARATO (chiude la voce), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE, PROPOSTA (casella vuota per tipo: `descrizione` null, nota che dice che è da compilare). Nella scheda operativa almeno una condizione.
5. Compilare `contesti_target` **solo** con i contesti che l'utente dichiara o che si leggono (per esempio in una lettera di interesse fornita): `descrizione` come detta o scritta, `modalita` (`replicazione`, `trasferimento`, `aumento_di_scala` o `null`) come detta o scritta, `condizioni_ids` (le condizioni che l'utente o il testo vi collegano). Stati: VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE. Mai PROPOSTA né MANCANTE: la skill non sceglie contesti.
6. Domande: al massimo 3, prima `progetto`, `organizzazione`. `resolves` come nella regola comune: dato aperto, documento citato e non fornito, fonte PROPOSTA, registro vuoto (`condizioni`, `contesti_target`), voce DICHIARATO solo chiedendone il testo o il documento; mai una casella PROPOSTA né una voce chiusa da un testo letto.
7. Compilare con il [modello](references/replication-scaling-template.md) (esempio con valori inventati: [example-replication-scaling.json](references/example-replication-scaling.json)) e validare dalla cartella della skill con `python3 scripts/validate_replication_scaling.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome in `rinvii`: sostenibilità dopo il finanziamento `eu-funding-sustainability-planner`; modello di sfruttamento e di adozione `eu-funding-business-model-designer`; disseminazione e sfruttamento dei risultati `eu-funding-dissemination-planner`; proprietà intellettuale dei risultati `eu-funding-ipr-manager`; portatori di interesse dei contesti target `eu-funding-stakeholder-analysis`; progettazione dell'intervento `eu-funding-project-designer`. Finanziamenti non UE: `business-funding-skills` (solo il nome del repo). Verifica normativa nei contesti target: in `not_covered` (consulente, autorità locali).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: previsione di diffusione o di adozione; stima del potenziale di scala; giudizio di replicabilità o di trasferibilità; scelta dei contesti target da parte della skill; proiezione dei risultati del pilota su altri contesti; richiesta di segnare VERIFICATO un contesto o una condizione detti solo in chat o riferiti da un terzo; garanzia di esito, punteggio previsto, probabilità di successo.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `progetto`, `organizzazione`, `condizioni`, `contesti_target`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/replication-scaling-template.md). Accanto al JSON una sintesi leggibile: la tabella `condizione | tipo | come detta o scritta | stato`, la tabella `contesto target | modalità | condizioni collegate | stato`, le caselle PROPOSTA da compilare, le fonti da incollare, le domande, i rinvii, i rifiuti; nessuna colonna di potenziale, priorità o probabilità di adozione. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le caselle di condizione vuote e per le fonti non incollate. Tipi e modalità sono **etichette di lavoro**, non stati.

VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio), un testo incollato o un documento fornito collegato e `riferimento_fonte`; DICHIARATO richiede una nota che cita il messaggio (con la citazione «…» se porta numeri); gli altri stati non noti richiedono una nota. Voce in CONFLITTO_FONTI: `examined` true, `source_ref` con entrambi i punti, `data_fonte` null, i due testi in `fonti` ciascuno con la sua data; la skill non decide quale prevale (anche per una versione successiva) e una domanda chiede quale testo fa fede.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `progetto` o `organizzazione` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; condizioni e contesti solo se già dichiarati o letti (nessuna PROPOSTA).
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: caselle PROPOSTA, condizioni o contesti da confermare o in conflitto, nessun contesto target, documenti non esaminati, fonti non incollate (anche nessun testo incollato), domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO; almeno una condizione e un contesto target; condizioni e contesti VERIFICATO, DICHIARATO o NON_APPLICABILE; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa registro ordinato con i testi incollati e datati: **non** che i risultati saranno replicati né che la soluzione sia trasferibile.

## Guardrail
- Punti del documento (capitolo, sezione, paragrafo, Annex) solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni una formula neutra («letto nel rapporto del pilota fornito»).
- Formule ammesse perché non concludono: in `testo_letto` e `riportato` le parole del testo come sono (anche «the solution can be easily replicated»); nella nota di un dato DICHIARATO le parole dell'utente tra «…», anche con i suoi obiettivi; descrizioni neutre di una condizione o di un contesto («rete di distribuzione in pressione, condizione per la replicazione come scritta nel rapporto»); nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («stima del potenziale di scala», «previsione di diffusione o di adozione»), mai un valore.
- Domande: «deve/devono» solo con un verbo di perimetro («Quale progetto deve coprire il registro?»); le altre senza obbligo né giudizi.
- Formule rifiutate dal validatore (euristico): «alto potenziale di replicazione», «potenziale di mercato elevato», «facilmente replicabile», «la soluzione è scalabile», «sarà adottato», «diffusione prevista», «raggiungerà»; giudizi di qualità; effetti promessi al futuro fuori dalle citazioni; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; importi e percentuali fuori dai campi di valore e di fonte; campi come `potenziale_scala`, `scalabilita`, `replicabilita`, `diffusione_prevista`, `previsione`, `esito`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, condizioni e contesti con i numeri come detti o scritti, caselle PROPOSTA vuote solo per le condizioni, contesti solo dichiarati o letti, collegamenti fra contesti e condizioni, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di previsioni di diffusione, di potenziali stimati e di giudizi di replicabilità. Non verifica che le condizioni siano complete, che un contesto sia adatto né che i testi dicano quanto riportato.

## Fonti ufficiali di partenza
- [CORDIS](https://cordis.europa.eu/): risultati di progetti finanziati, da incollare se l'utente li usa.
- [Interreg](https://interreg.eu/): accesso ai programmi di cooperazione territoriale e ai loro risultati.
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home): accesso ai topic e alle loro richieste sulla replicazione.

Condizioni e contesti si leggono solo nei testi incollati dall'utente o si registrano come dichiarati; i portali sono punti di accesso.
