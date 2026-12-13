---
name: eu-funding-impact-assessment
description: Ordinare i percorsi d'impatto di una proposta o di un progetto UE (scientifico, economico e tecnologico, sociale) con gli outcome e gli impatti attesi solo come letti nella call o nel topic incollati e i percorsi (risultato, destinatari, descrizione) solo come dichiarati dall'utente o letti nella proposta; la skill può proporre caselle vuote per dimensione, mai stime quantitative dell'impatto, giudizi sull'eccellenza o sull'ambizione né impatti dati per certi.
---

# Percorsi d'impatto di una proposta UE

## Obiettivo
Mettere in fila, per una proposta o un progetto UE, **gli outcome e gli impatti attesi** dalla call o dal topic (expected outcomes ed expected impacts del work programme, o risultati attesi dell'avviso dell'autorità di gestione), **solo come letti** nel testo incollato, e **i percorsi d'impatto** del progetto per dimensione (scientifica, economica e tecnologica, sociale), con il risultato da cui partono, i destinatari e la descrizione, **come dichiarati dall'utente o letti** nella proposta o nei documenti forniti. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_impact_assessment.py`.

La skill **può proporre la forma**: la dimensione del percorso, il collegamento a un outcome o impatto atteso e caselle PROPOSTA senza contenuto («percorso sociale da indicare»). **Non inventa** outcome o impatti attesi, risultati, destinatari né percorsi; **non stima** l'impatto (nessuna quantità, valore o portata), non giudica l'eccellenza, l'ambizione o la rilevanza della proposta e non dà un impatto per certo.

Attivare quando l'utente vuole ordinare i percorsi d'impatto di una proposta o di un progetto UE rispetto a quanto il topic si attende. Non attivare per la catena completa del cambiamento, per gli indicatori, per l'analisi costi-benefici o per il piano di disseminazione e sfruttamento (vedi Rinvii).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo («il consulente dice che l'impatto è altissimo») è DICHIARATO con nota sulla provenienza, mai VERIFICATO. Nessun dato personale: gruppi e organizzazioni, mai persone nominate.

In ordine di priorità, e che cosa basta per dichiararli:
1. `progetto`: basta l'acronimo o la descrizione della proposta o del progetto con le parole dell'utente, oppure il titolo letto nel testo incollato (VERIFICATO). Nessun progetto citato: MANCANTE.
2. `organizzazione`: l'organizzazione proponente o beneficiaria per cui si tiene la scheda; per chi parla in prima persona senza nominarla basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio, anche in una richiesta di soli pareri; vale lo stesso per una richiesta rivolta alla skill, anche all'imperativo o senza soggetto (vedi «Soggetto della richiesta»); `organizzazione` resta MANCANTE solo se il messaggio parla esplicitamente di terzi o di «tutti»/«qualsiasi».

Soggetto della richiesta: una richiesta rivolta alla skill, anche all'imperativo («fammi…», «dimmi…», «calcolami…», «controllami…») o senza soggetto espresso, vale come richiesta dell'utente per la propria organizzazione: quando la scheda registra il soggetto (`organizzazione` o `beneficiario`), è «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio. Resta MANCANTE solo se il messaggio parla esplicitamente di terzi («per un nostro cliente», «di un'altra organizzazione») o di «tutti»/«qualsiasi» («fammi il registro di tutti i progetti europei»).

Perimetro: un progetto richiamato anche senza nome apre la scheda; un percorso detto anche senza destinatari apre una voce DICHIARATO; una richiesta di soli pareri senza progetto («il nostro impatto è abbastanza alto?») non apre voci: `progetto` MANCANTE ed esito BLOCCATO_DA_DATI. «Tutti» o «qualsiasi» progetto senza nominarne uno: MANCANTE.

## Procedura
1. Registrare `progetto` e `organizzazione` come DICHIARATO (nota che cita il messaggio e la data della conversazione), VERIFICATO (letti in un testo incollato, esaminato e datato), DA_CONFERMARE o MANCANTE.
2. Elencare in `fonti_da_consultare` le categorie `call_o_topic` (testo della call o del topic con outcome e impatti attesi, o avviso dell'autorità di gestione) e `proposta` (bozza o testo della proposta, sezione sull'impatto). Esaminata solo se il testo è incollato; **un testo scaricato o citato senza incollarlo resta PROPOSTA**; testo senza data: DA_CONFERMARE. L'utente può dichiarare `proposta` NON_APPLICABILE («la proposta non è ancora scritta»), nota che cita il messaggio.
3. Elencare in `documenti` i documenti dell'utente (`studio_o_evidenza`, `piano_di_sfruttamento`, `documento_interno`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO.
4. Compilare `attesi_call` solo con gli outcome e gli impatti letti nella call o nel topic incollati: `tipo` (`expected_outcome`, `expected_impact`), `descrizione` come scritta, `testo_letto`, `riferimento_fonte`, `fonti_ids` (con una fonte `call_o_topic` esaminata). Stati: VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE (per dichiarazione dell'utente). Mai DICHIARATO né scritti a memoria.
5. Compilare `percorsi`, uno per percorso: `dimensione` (`scientifico`, `economico_tecnologico`, `sociale`), `descrizione` (obbligatoria salvo PROPOSTA), `risultato` (il risultato del progetto da cui parte), `destinatari`, `attesi_ids` (id degli attesi a cui il percorso risponde, come detto o letto, oppure proposto in una casella PROPOSTA), `testo_letto` e `riferimento_fonte` se letto, `fonti_ids`, `documenti_ids`. Numeri: in un percorso letto compaiono nel testo letto; in un percorso dichiarato nella citazione «…» dell'utente; la skill non ne aggiunge. Nella scheda operativa c'è almeno un percorso per dimensione, anche come casella PROPOSTA o NON_APPLICABILE (per dichiarazione dell'utente, per esempio in un programma senza percorsi scientifici). Stati: VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI (risultato e destinatari null, `fonti` con ciò che ciascun testo riporta), NON_APPLICABILE, PROPOSTA. Mai MANCANTE.
6. Caselle PROPOSTA: solo `dimensione` e `attesi_ids`, tutti i contenuti `null`, nota che dice che è una casella proposta da compilare o confermare; nessun testo letto, fonte o documento collegato. Una PROPOSTA non chiude la scheda e non si eleva per silenzio dell'utente.
7. Domande: al massimo 3, prima `progetto`, `organizzazione`. `resolves` come nella regola comune: dato aperto, documento citato e non fornito, fonte PROPOSTA, registro vuoto (`percorsi`), percorso DICHIARATO solo chiedendone il testo o il documento; mai una casella PROPOSTA né una voce chiusa da un testo letto.
8. Compilare con il [modello](references/impact-assessment-template.md) (esempio con valori inventati: [example-impact-assessment.json](references/example-impact-assessment.json)) e validare dalla cartella della skill con `python3 scripts/validate_impact_assessment.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome in `rinvii`: catena del cambiamento e assunzioni `eu-funding-theory-of-change`; indicatori e piano di monitoraggio `eu-funding-monitoring-evaluation`; analisi costi-benefici `eu-funding-cost-benefit-analysis`; comunicazione, disseminazione e sfruttamento `eu-funding-dissemination-planner`; sostenibilità dopo il progetto `eu-funding-sustainability-planner`; replicabilità e scalabilità `eu-funding-replication-scaling`; testo della sezione sull'impatto `eu-funding-proposal-drafter`. Finanziamenti non UE: `business-funding-skills` (solo il nome del repo).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: stima quantitativa dell'impatto; giudizio sull'eccellenza o sull'ambizione della proposta; outcome o impatti attesi scritti a memoria; percorsi aggiunti a memoria; impatto dato per certo; richiesta di segnare VERIFICATO un percorso detto solo in chat o riferito da un terzo; garanzia di esito, punteggio previsto, probabilità di successo.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `progetto`, `organizzazione`, `attesi_call`, `percorsi`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/impact-assessment-template.md). Accanto al JSON una sintesi leggibile: gli outcome e gli impatti attesi come letti, la tabella `percorso | dimensione | risultato | destinatari | risponde a | stato`, le caselle PROPOSTA da compilare, le fonti da incollare, le domande, i rinvii, i rifiuti; nessuna stima né giudizio. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le caselle vuote e per le fonti non incollate. Dimensioni e tipi sono **etichette di lavoro**, non stati.

Regole: VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio), un testo incollato collegato e `riferimento_fonte`; DICHIARATO richiede una nota che cita il messaggio (con la citazione «…» se porta numeri); gli altri stati non noti richiedono una nota. Voce in CONFLITTO_FONTI: `examined` true, `source_ref` con entrambi i punti, `data_fonte` null, risultato e destinatari null, i due testi in `fonti` ciascuno con la sua data; la skill non decide quale prevale e una domanda chiede quale testo fa fede.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `progetto` o `organizzazione` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; percorsi solo se già dichiarati dall'utente o letti in un testo fornito (nessuna casella PROPOSTA).
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: caselle PROPOSTA, percorsi o attesi da confermare, non verificabili o in conflitto, nessun percorso, documenti non esaminati, fonti non incollate (anche nessun testo incollato), domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO; un percorso per dimensione; ogni percorso VERIFICATO, DICHIARATO o NON_APPLICABILE; attesi VERIFICATO o NON_APPLICABILE; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa percorsi ordinati con i testi incollati e datati: non che l'impatto avverrà né che risponda a quanto il topic si attende.

## Guardrail
- Punti del documento solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni una formula neutra («letto nel topic incollato»).
- Formule ammesse perché non concludono: in `testo_letto` e `riportato` le parole del testo come sono (anche «significant impact»); descrizioni sostantivate dei percorsi («adozione della tecnica da parte di altri consorzi», «acqua risparmiata»); nella nota di un dato DICHIARATO le parole dell'utente tra «…», anche con i suoi giudizi; il nome del criterio di valutazione letto («criterio di eccellenza»); nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («stima quantitativa dell'impatto», «giudizio sull'eccellenza»), mai un valore.
- Domande: «deve/devono» solo con un verbo di perimetro («Quale progetto deve coprire la scheda dell'impatto?»); le altre senza obbligo né giudizi.
- Formule rifiutate dal validatore (euristico): «impatto significativo», «impatto elevato», «impatto trasformativo»; «il valore dell'impatto è…», «entità dei benefici stimata»; «proposta ambiziosa», «progetto eccellente», «risultato all'avanguardia»; numeri non presenti nel testo letto o nella citazione dell'utente; attesi non letti nella call o nel topic; verbi al futuro che promettono un effetto («porterà», «genererà»); nessi dati per dimostrati; giudizi di qualità; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; campi come `quantificazione`, `eccellenza`, `ambizione`, `beneficio_stimato`, `moltiplicatore`, `portata`, `stima`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, attesi solo letti nella call o nel topic, percorsi letti con parole e punto o dichiarati con numeri nella citazione, un percorso per dimensione, collegamenti agli attesi, caselle PROPOSTA senza contenuto, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di stime, giudizi e impatti promessi. Non valuta l'impatto, non verifica che i percorsi rispondano agli attesi né che i testi dicano quanto riportato.

## Fonti ufficiali di partenza
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home): accesso ai work programme e ai testi dei topic con outcome e impatti attesi.

Outcome e impatti attesi si leggono solo nei testi incollati dall'utente; il portale è un punto di accesso.
