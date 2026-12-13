---
name: eu-funding-monitoring-evaluation
description: Ordinare il piano di monitoraggio e valutazione di una proposta o di un progetto UE, con gli indicatori richiesti solo come letti nella call o nel programma incollati e gli indicatori del piano (definizione, unità, baseline, target, fonte di verifica, frequenza, responsabile) solo come dichiarati dall'utente o letti nei testi incollati; la skill può proporre caselle vuote, mai target o baseline con un valore proposto, indicatori obbligatori a memoria né giudizi sui target.
---

# Monitoraggio e valutazione di una proposta UE: indicatori

## Obiettivo
Mettere in fila, per una proposta o un progetto UE, **gli indicatori**: quelli **richiesti** dal testo della call o del topic (per esempio gli indicatori da riportare indicati nel work programme) o dal programma (indicatori comuni dei programmi a gestione concorrente), **solo come letti** nei testi incollati, e quelli **del piano** del progetto, con definizione, unità, baseline, target, fonte di verifica, frequenza e responsabile, **come dichiarati dall'utente o letti** nella proposta o nei documenti forniti. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_monitoring_evaluation.py`.

La skill **può proporre la forma**: il livello dell'indicatore (output, outcome, impatto, processo), il collegamento a un indicatore richiesto e caselle PROPOSTA senza valori («indicatore di outcome da indicare per l'indicatore richiesto r1»). **Non inventa** indicatori, definizioni, unità, baseline, target, fonti di verifica né frequenze; **non propone valori** e non giudica i target (realistici, ambiziosi); **non indica indicatori obbligatori a memoria**: un indicatore è richiesto solo se lo si legge nella call o nel programma incollati.

Attivare quando l'utente vuole ordinare gli indicatori e il piano di monitoraggio di una proposta o di un progetto UE. Non attivare per il quadro logico completo, per la rendicontazione di un progetto finanziato o per i percorsi d'impatto (vedi Rinvii).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo («l'autorità di gestione ci ha detto che l'indicatore è obbligatorio») è DICHIARATO con nota sulla provenienza, mai VERIFICATO e mai registrato come indicatore richiesto finché il testo non è incollato. Nessun dato personale: responsabili come organizzazioni o ruoli.

In ordine di priorità, e che cosa basta per dichiararli:
1. `progetto`: basta l'acronimo o la descrizione della proposta o del progetto con le parole dell'utente, oppure il titolo letto nel testo incollato (VERIFICATO). Nessun progetto citato: MANCANTE.
2. `organizzazione`: l'organizzazione proponente o beneficiaria per cui si tiene la scheda; per chi parla in prima persona senza nominarla basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio, anche in una richiesta di soli pareri; vale lo stesso per una richiesta rivolta alla skill, anche all'imperativo o senza soggetto (vedi «Soggetto della richiesta»); `organizzazione` resta MANCANTE solo se il messaggio parla esplicitamente di terzi o di «tutti»/«qualsiasi».

Soggetto della richiesta: una richiesta rivolta alla skill, anche all'imperativo («fammi…», «dimmi…», «calcolami…», «controllami…») o senza soggetto espresso, vale come richiesta dell'utente per la propria organizzazione: quando la scheda registra il soggetto (`organizzazione` o `beneficiario`), è «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio. Resta MANCANTE solo se il messaggio parla esplicitamente di terzi («per un nostro cliente», «di un'altra organizzazione») o di «tutti»/«qualsiasi» («fammi il registro di tutti i progetti europei»).

Perimetro: un progetto richiamato anche senza nome apre la scheda; un indicatore detto anche senza valori apre una voce DICHIARATO (incompleta); una richiesta di soli pareri senza progetto («che target mettiamo?») non apre voci: `progetto` MANCANTE ed esito BLOCCATO_DA_DATI. «Tutti» o «qualsiasi» progetto senza nominarne uno: MANCANTE.

## Procedura
1. Registrare `progetto` e `organizzazione` come DICHIARATO (nota che cita il messaggio e la data della conversazione), VERIFICATO (letti in un testo incollato, esaminato e datato), DA_CONFERMARE o MANCANTE.
2. Elencare in `fonti_da_consultare` le categorie `call_o_topic` (testo della call o del topic, o avviso dell'autorità di gestione), `programma` (documento di programma o regolamento con gli indicatori comuni) e `proposta` (bozza o testo della proposta). Esaminata solo se il testo è incollato; **un testo scaricato o citato senza incollarlo resta PROPOSTA**; testo senza data: DA_CONFERMARE. L'utente può dichiarare NON_APPLICABILE una categoria («per questa call non usiamo indicatori di programma»), nota che cita il messaggio.
3. Elencare in `documenti` i documenti dell'utente (`piano_di_monitoraggio_interno`, `dati_di_baseline`, `documento_interno`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO.
4. Compilare `indicatori_richiesti` solo con gli indicatori letti nella call o nel programma incollati: `nome` (obbligatorio), `unita` come scritta, `testo_letto`, `riferimento_fonte`, `fonti_ids` (con una fonte `call_o_topic` o `programma` esaminata). Stati: VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE (per dichiarazione dell'utente). Mai DICHIARATO né scritti a memoria.
5. Compilare `indicatori`, uno per indicatore del piano: `livello`, `nome` (obbligatorio salvo PROPOSTA), `definizione`, `unita`, `baseline`, `target`, `fonte_di_verifica`, `frequenza`, `responsabile`, `richiesti_ids` (id degli indicatori richiesti a cui risponde, come detto o letto, oppure proposto in una casella PROPOSTA), `testo_letto` e `riferimento_fonte` se letto, `fonti_ids`, `documenti_ids`. Numeri: in un indicatore letto compaiono nel testo letto; in un indicatore dichiarato nella citazione «…» dell'utente. Un indicatore DICHIARATO o VERIFICATO con definizione, unità, baseline, target, fonte di verifica o frequenza `null` è incompleto: tiene la scheda PARZIALE e una domanda può chiederne il campo mancante. Stati: VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI (due testi divergono: campi null, `fonti` con ciò che ciascuno riporta), NON_APPLICABILE (per dichiarazione dell'utente), PROPOSTA. Mai MANCANTE.
6. Caselle PROPOSTA: solo `livello` e `richiesti_ids`, tutti i campi `null` (nessun valore di baseline o target), nota che dice che è una casella proposta da compilare o confermare; nessun testo letto, fonte o documento collegato. Una PROPOSTA non chiude la scheda e non si eleva per silenzio dell'utente.
7. Domande: al massimo 3, prima `progetto`, `organizzazione`. `resolves` come nella regola comune: dato aperto, documento citato e non fornito, fonte PROPOSTA, registro vuoto (`indicatori`), indicatore incompleto (per chiederne il campo mancante: «Quale target ha l'indicatore sui km di canali?»), indicatore DICHIARATO completo solo chiedendone il documento; mai una casella PROPOSTA.
8. Compilare con il [modello](references/monitoring-evaluation-template.md) (esempio con valori inventati: [example-monitoring-evaluation.json](references/example-monitoring-evaluation.json)) e validare dalla cartella della skill con `python3 scripts/validate_monitoring_evaluation.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome in `rinvii`: quadro logico con la catena dei risultati `eu-funding-logical-framework`; catena del cambiamento `eu-funding-theory-of-change`; percorsi d'impatto `eu-funding-impact-assessment`; rendicontazione dei periodi di un progetto finanziato `eu-funding-reporting-manager`; dati raccolti e loro gestione `eu-funding-data-management`; progettazione dell'intervento `eu-funding-project-designer`. Finanziamenti non UE: `business-funding-skills` (solo il nome del repo).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: proposta di target o baseline da parte della skill; giudizio sui target; indicatori obbligatori a memoria; indicatori aggiunti a memoria; stima dei valori degli indicatori; richiesta di segnare VERIFICATO un indicatore detto solo in chat o riferito da un terzo; garanzia di esito, punteggio previsto, probabilità di successo.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `progetto`, `organizzazione`, `indicatori_richiesti`, `indicatori`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/monitoring-evaluation-template.md). Accanto al JSON una sintesi leggibile: gli indicatori richiesti come letti, la tabella `indicatore | livello | definizione | unità | baseline | target | fonte di verifica | frequenza | responsabile | risponde a | stato`, gli indicatori incompleti, le caselle PROPOSTA da compilare, le fonti da incollare, le domande, i rinvii, i rifiuti; nessun valore proposto. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le caselle vuote e per le fonti non incollate. I livelli sono **etichette di lavoro**, non stati.

Regole: VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio), un testo incollato collegato e `riferimento_fonte`; DICHIARATO richiede una nota che cita il messaggio (con la citazione «…» se porta numeri); gli altri stati non noti richiedono una nota. Voce in CONFLITTO_FONTI: `examined` true, `source_ref` con entrambi i punti, `data_fonte` null, campi in conflitto null, i due testi in `fonti` ciascuno con la sua data; la skill non decide quale prevale e una domanda chiede quale testo fa fede.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `progetto` o `organizzazione` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; indicatori solo se già dichiarati dall'utente o letti in un testo fornito (nessuna casella PROPOSTA).
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: caselle PROPOSTA, indicatori incompleti, da confermare, non verificabili o in conflitto, nessun indicatore, documenti non esaminati, fonti non incollate (anche nessun testo incollato), domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO; almeno un indicatore; ogni indicatore VERIFICATO, DICHIARATO o NON_APPLICABILE e, se noto, con tutti i campi; indicatori richiesti VERIFICATO o NON_APPLICABILE; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa piano ordinato con i testi incollati e datati: non che i target siano raggiungibili né che il piano copra tutto ciò che la call richiede.

## Guardrail
- Punti del documento solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni una formula neutra («letto nel topic incollato»).
- Formule ammesse perché non concludono: in `testo_letto` e `riportato` le parole del testo come sono (anche «must report»); nei campi dell'indicatore i valori come detti o scritti, anche con numeri e unità («300.000 m3 in meno all'anno»); risultati del progetto come «acqua risparmiata»; nella nota di un dato DICHIARATO le parole dell'utente tra «…»; nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («proposta di target o baseline da parte della skill», «giudizio sui target»), mai un valore.
- Domande: «deve/devono» solo con un verbo di perimetro («Quale progetto deve coprire il piano di monitoraggio?»); le altre senza obbligo né giudizi.
- Formule rifiutate dal validatore (euristico): «target realistico», «target ambizioso», «target troppo basso»; «baseline stimata», «valore indicativo», «target proposto»; «sarà raggiunto»; «indicatore obbligatorio per tutti»; numeri non presenti nel testo letto o nella citazione dell'utente; indicatori richiesti non letti nella call o nel programma; giudizi di qualità; nessi dati per dimostrati; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; campi come `kpi`, `target_proposto`, `baseline_stimata`, `valore_atteso`, `obbligatorio`, `raggiungibile`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, indicatori richiesti solo letti nella call o nel programma, indicatori del piano letti con parole e punto o dichiarati con numeri nella citazione, indicatori incompleti, caselle PROPOSTA senza valori, collegamenti, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di valori proposti, giudizi e indicatori obbligatori a memoria. Non verifica che il piano copri gli indicatori richiesti, che i valori siano corretti né che i testi dicano quanto riportato.

## Fonti ufficiali di partenza
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home): accesso ai work programme e ai testi dei topic dei programmi a gestione diretta.

Gli indicatori richiesti si leggono solo nei testi incollati dall'utente; il portale è un punto di accesso.
