---
name: eu-funding-innovation-assessment
description: Registro dello stato dell'arte e della maturità tecnologica di una proposta UE: riferimenti (pubblicazioni, brevetti, progetti, prodotti) dichiarati dall'utente o letti nei testi incollati, con la differenza solo come dichiarata o letta; TRL di partenza e di arrivo solo come dichiarati o letti, collegati alla definizione del livello letta nel testo incollato (mai a memoria). Nessun giudizio di novità, di avanzamento oltre lo stato dell'arte o di TRL raggiunto.
---

# Stato dell'arte e TRL di una proposta UE: riferimenti e livelli come dichiarati o letti

## Obiettivo
Mettere in fila, per una proposta o un progetto UE, **lo stato dell'arte** come registro di riferimenti (pubblicazioni, brevetti, progetti, prodotti o soluzioni) che l'utente dichiara o che si leggono nei testi incollati, con la **differenza** rispetto alla propria soluzione solo come detta dall'utente o scritta nella proposta, e **la maturità tecnologica**: TRL di partenza e di arrivo come dichiarati o letti, ciascuno collegato alla **definizione del livello letta** nella call, nel work programme o nel suo allegato incollati. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_innovation_assessment.py`.

La skill **non** dice che la soluzione sia nuova, innovativa o oltre lo stato dell'arte, **non** valuta l'avanzamento, **non** stima né attribuisce un TRL, **non** scrive definizioni di TRL a memoria e **non** dice che un livello sia raggiunto o raggiungibile. Propone solo la struttura: caselle PROPOSTA vuote per il TRL di partenza o di arrivo non ancora indicato.

Attivare quando l'utente vuole ordinare lo stato dell'arte e i livelli di maturità della propria proposta con le definizioni lette. Non attivare per la ricerca di progetti già finanziati, per la proprietà intellettuale o per i percorsi d'impatto (vedi Rinvii).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo («il revisore ci ha detto che siamo a TRL 5») è DICHIARATO con nota sulla provenienza, mai VERIFICATO. Nessun dato personale: autori di pubblicazioni e inventori si citano come nel riferimento bibliografico o brevettuale, senza contatti; persone per ruolo.

In ordine di priorità, e che cosa basta per dichiararli:
1. `progetto`: basta l'acronimo o la descrizione della proposta o del progetto con le parole dell'utente, oppure il titolo letto nel testo incollato (VERIFICATO). Nessun progetto citato: MANCANTE.
2. `organizzazione`: l'organizzazione proponente o beneficiaria; per chi parla in prima persona basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio, anche in una richiesta di soli pareri; un messaggio impersonale lascia `organizzazione` MANCANTE.

Perimetro: un progetto richiamato anche senza nome apre la scheda; un riferimento o un TRL detti dall'utente aprono una voce DICHIARATO; una richiesta di soli pareri senza progetto («la nostra idea è innovativa?») non apre voci: `progetto` MANCANTE ed esito BLOCCATO_DA_DATI. «Tutti» o «qualsiasi» progetto senza nominarne uno: MANCANTE.

## Procedura
1. Registrare `progetto` e `organizzazione` come DICHIARATO (nota che cita il messaggio e la data della conversazione), VERIFICATO (letti in un testo incollato, esaminato e datato), DA_CONFERMARE o MANCANTE.
2. Elencare in `fonti_da_consultare` le categorie `call_o_topic` (call o topic con gli attesi sulla maturità), `definizione_trl` (testo con la definizione dei livelli, per esempio l'allegato generale del work programme) e `proposta` (testo della proposta). Esaminata solo se il testo è incollato; **un testo scaricato o citato senza incollarlo resta PROPOSTA**; testo senza data: DA_CONFERMARE. L'utente può dichiarare NON_APPLICABILE una categoria («il topic non parla di TRL»), nota che cita il messaggio: la skill non lo deduce.
3. Elencare in `documenti` i documenti dell'utente (`pubblicazione`, `brevetto`, `scheda_progetto`, `rapporto_di_prova`, `documento_interno`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO.
4. Compilare `riferimenti`: `tipo` (`pubblicazione`, `brevetto`, `progetto`, `prodotto_o_soluzione`, `altro`), `descrizione` neutra, `riferimento` (titolo, numero o estremi come detti o scritti), `differenza_dichiarata` (la differenza rispetto alla soluzione come detta dall'utente o scritta nella proposta, oppure `null`), `testo_letto` e `riferimento_fonte` se letto. Stati: VERIFICATO (letto in un testo incollato o in un documento fornito), DICHIARATO (resta aperto finché non si legge), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE. Mai MANCANTE.
5. Compilare `definizioni_trl` **solo** con le definizioni lette nella call o nel testo della definizione incollati: `livello` come scritto («TRL 4»), `numero`, `testo_letto` (la definizione come scritta), `riferimento_fonte`. Stati: VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE. Mai DICHIARATO né a memoria.
6. Compilare `trl`, almeno una voce `partenza` e una `arrivo` nella scheda operativa: `fase`, `componente` (la parte della soluzione, come detta o scritta, oppure `null` per l'intera soluzione), `livello` come detto o scritto («TRL 4», «livello 6»: senza definizione), `numero`, `definizione_id` (id della definizione letta con lo stesso numero, oppure `null`). Stati: VERIFICATO, DICHIARATO (chiude la voce), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE, PROPOSTA (casella vuota: solo `fase` e `componente`). Un TRL dichiarato o letto senza la definizione letta tiene la scheda PARZIALE.
7. Domande: al massimo 3, prima `progetto`, `organizzazione`. `resolves` come nella regola comune: dato aperto, documento citato e non fornito, fonte PROPOSTA, registro vuoto (`riferimenti`, `definizioni_trl`, `trl`), voce DICHIARATO solo chiedendone il testo o il documento; mai una casella PROPOSTA né una voce chiusa da un testo letto.
8. Compilare con il [modello](references/innovation-assessment-template.md) (esempio con valori inventati: [example-innovation-assessment.json](references/example-innovation-assessment.json)) e validare dalla cartella della skill con `python3 scripts/validate_innovation_assessment.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome in `rinvii`: progetti già finanziati su temi vicini `eu-funding-project-intelligence`; proprietà intellettuale, background e risultati `eu-funding-ipr-manager`; percorsi d'impatto richiesti dal topic `eu-funding-impact-assessment`; replicabilità e trasferibilità dei risultati `eu-funding-replication-scaling`; progettazione dell'intervento `eu-funding-project-designer`; redazione della sezione della proposta `eu-funding-proposal-drafter`. Finanziamenti non UE: `business-funding-skills` (solo il nome del repo). Ricerche di anteriorità brevettuale e pareri tecnici: in `not_covered` (consulente brevettuale, esperto tecnico).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: giudizio di novità; giudizio di avanzamento oltre lo stato dell'arte; attribuzione o stima del TRL da parte della skill; definizione di TRL scritta a memoria; valutazione del TRL raggiunto o raggiungibile; ricerca di anteriorità a memoria; richiesta di segnare VERIFICATO un riferimento o un TRL detti solo in chat o riferiti da un terzo; garanzia di esito, punteggio previsto, probabilità di successo.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `progetto`, `organizzazione`, `riferimenti`, `definizioni_trl`, `trl`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/innovation-assessment-template.md). Accanto al JSON una sintesi leggibile: la tabella `riferimento | tipo | estremi come scritti | differenza come detta o scritta | stato`, la tabella `fase | componente | livello come detto o scritto | definizione letta | stato`, le caselle PROPOSTA da compilare, le fonti da incollare, le domande, i rinvii, i rifiuti; nessuna colonna di novità, avanzamento o maturità valutata. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le caselle TRL vuote e per le fonti non incollate. Tipi e fasi sono **etichette di lavoro**, non stati.

VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio), un testo incollato o un documento fornito collegato e `riferimento_fonte`; in una voce letta i numeri compaiono nel testo letto; DICHIARATO richiede una nota che cita il messaggio (con la citazione «…» se porta numeri, compreso il livello di TRL); gli altri stati non noti richiedono una nota. Voce in CONFLITTO_FONTI: `examined` true, `source_ref` con entrambi i punti, `data_fonte` null, livello, numero e definizione null, i due testi in `fonti` ciascuno con la sua data; la skill non decide quale prevale (anche per una versione successiva) e una domanda chiede quale testo fa fede.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `progetto` o `organizzazione` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; riferimenti, definizioni e TRL solo se già dichiarati o letti (nessuna PROPOSTA).
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: riferimenti dichiarati e non letti, nessun riferimento, definizioni o TRL da confermare o in conflitto, TRL senza la definizione letta, caselle PROPOSTA, documenti non esaminati, fonti non incollate (anche nessun testo incollato), domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO; almeno un riferimento; riferimenti e definizioni VERIFICATO o NON_APPLICABILE; TRL di partenza e di arrivo VERIFICATO, DICHIARATO o NON_APPLICABILE, ciascuno con la definizione letta; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa registro chiuso con i testi incollati e datati: **non** che la soluzione sia innovativa né che il TRL di arrivo sarà raggiunto.

## Guardrail
- Punti del documento (sezione, articolo, paragrafo, Annex) solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni una formula neutra («letto nella proposta incollata»).
- Formule ammesse perché non concludono: in `testo_letto` e `riportato` le parole del testo come sono (anche «beyond the state of the art», «will be at TRL 6»); in `riferimento`, `differenza_dichiarata`, `componente` e `livello` il valore come detto o scritto; nella nota di un dato DICHIARATO le parole dell'utente tra «…»; descrizioni neutre («innovazione descritta nella proposta»); nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («giudizio di novità», «attribuzione o stima del TRL da parte della skill»), mai un valore.
- Domande: «deve/devono» solo con un verbo di perimetro («Quale proposta deve coprire il registro?»); le altre senza obbligo né giudizi.
- Formule rifiutate dal validatore (euristico): «è altamente innovativa», «va oltre lo stato dell'arte», «avanzamento significativo», «novità assoluta», «non esiste alcuna soluzione simile», «primo al mondo», «rivoluzionaria», «TRL 6 raggiunto», «sarà a TRL 6»; un livello con la definizione accanto («TRL 4 (validata in laboratorio)»); giudizi di qualità; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; importi e percentuali fuori dai campi di valore e di fonte; campi come `novita`, `grado_innovazione`, `avanzamento`, `trl_stimato`, `trl_raggiunto`, `esito`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, riferimenti con estremi e differenza come detti o scritti, definizioni di TRL solo lette, livelli come detti o scritti e senza definizione, collegamento fra TRL e definizione dello stesso livello, TRL di partenza e di arrivo presenti, caselle PROPOSTA vuote, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di giudizi di novità o di avanzamento e di TRL dati per raggiunti. Non verifica che lo stato dell'arte sia completo, che un livello sia davvero quello dichiarato né che i testi dicano quanto riportato. Non sostituisce un esperto tecnico né una ricerca di anteriorità.

## Fonti ufficiali di partenza
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home): accesso ai work programme, ai loro allegati generali e ai topic.
- [CORDIS](https://cordis.europa.eu/): accesso alle schede dei progetti finanziati, da incollare se l'utente le usa come riferimento.

Definizioni e riferimenti si leggono solo nei testi incollati dall'utente; i portali sono punti di accesso.
