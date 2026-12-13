---
name: eu-funding-sustainability-planner
description: Ordinare le misure di sostenibilità dopo la fine di un progetto UE (finanziaria, istituzionale, tecnica) con il risultato o bene interessato, il responsabile, il periodo e la fonte di finanziamento solo come dichiarati dall'utente o letti nei testi incollati (call o topic, proposta, lettere di impegno, delibere, piani); la skill può proporre caselle vuote per dimensione, mai fonti di finanziamento future date per acquisite né previsioni di sostenibilità.
---

# Sostenibilità dopo il progetto UE: misure

## Obiettivo
Mettere in fila, per una proposta o un progetto UE, **le misure con cui risultati e beni restano in uso dopo la fine del progetto**, per dimensione (finanziaria, istituzionale, tecnica), con il risultato o bene interessato, il responsabile, il periodo e la fonte di finanziamento, **come dichiarati dall'utente o letti** nei testi che incolla: il testo della call o del topic, la bozza della proposta, le lettere di impegno, le delibere e gli atti, i piani finanziari o di business forniti. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_sustainability_planner.py`.

La skill **può proporre la forma**: la dimensione e caselle PROPOSTA senza contenuto («misura istituzionale da indicare»). **Non inventa** misure, responsabili, periodi né fonti di finanziamento; **non dà per acquisita** una fonte di finanziamento futura (un finanziamento detto dall'utente resta come detto, uno scritto in una delibera o in una lettera incollata resta come scritto); **non prevede** se i risultati saranno sostenibili e non giudica il piano.

Attivare quando l'utente vuole ordinare le misure di sostenibilità di una proposta o di un progetto UE. Non attivare per il modello di business, per la replicabilità, per l'analisi costi-benefici o per gli obblighi successivi alla chiusura di un progetto finanziato (vedi Rinvii).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo («l'assessorato ci ha detto che i fondi ci sono») è DICHIARATO con nota sulla provenienza, mai VERIFICATO finché la delibera o la lettera non sono incollate. Nessun dato personale: responsabili come organizzazioni, organi o ruoli.

In ordine di priorità, e che cosa basta per dichiararli:
1. `progetto`: basta l'acronimo o la descrizione della proposta o del progetto con le parole dell'utente, oppure il titolo letto nel testo incollato (VERIFICATO). Nessun progetto citato: MANCANTE.
2. `organizzazione`: l'organizzazione proponente o beneficiaria per cui si tiene la scheda; per chi parla in prima persona senza nominarla basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio, anche in una richiesta di soli pareri; vale lo stesso per una richiesta rivolta alla skill, anche all'imperativo o senza soggetto (vedi «Soggetto della richiesta»); `organizzazione` resta MANCANTE solo se il messaggio parla esplicitamente di terzi o di «tutti»/«qualsiasi».

Soggetto della richiesta: una richiesta rivolta alla skill, anche all'imperativo («fammi…», «dimmi…», «calcolami…», «controllami…») o senza soggetto espresso, vale come richiesta dell'utente per la propria organizzazione: quando la scheda registra il soggetto (`organizzazione` o `beneficiario`), è «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio. Resta MANCANTE solo se il messaggio parla esplicitamente di terzi («per un nostro cliente», «di un'altra organizzazione») o di «tutti»/«qualsiasi» («fammi il registro di tutti i progetti europei»).

Perimetro: il progetto si apre con la voce minima (DICHIARATO con le parole dell'utente, anche senza nome; esito al più PARZIALE) quando il messaggio porta un contenuto sul progetto: un fatto, un testo incollato, una call o un programma nominati («il nostro progetto LIFE»), una componente descritta («la nostra piattaforma per gli agricoltori»); parole generiche che indicano solo il progetto («il nostro progetto», «la nostra idea», «la nostra soluzione») non sono un contenuto; una misura detta anche senza responsabile apre una voce DICHIARATO; una domanda di soli pareri senza alcun contenuto («il nostro progetto sarà sostenibile?») non apre voci: `progetto` MANCANTE ed esito BLOCCATO_DA_DATI. «Tutti» o «qualsiasi» progetto senza nominarne uno: MANCANTE.

## Procedura
1. Registrare `progetto` e `organizzazione` come DICHIARATO (nota che cita il messaggio e la data della conversazione), VERIFICATO (letti in un testo incollato, esaminato e datato), DA_CONFERMARE o MANCANTE.
2. Elencare in `fonti_da_consultare` le categorie `call_o_topic` (testo della call o del topic, o avviso dell'autorità di gestione, con eventuali condizioni sull'uso dei risultati dopo il progetto) e `proposta` (bozza o testo della proposta). Esaminata solo se il testo è incollato; **un testo scaricato o citato senza incollarlo resta PROPOSTA**; testo senza data: DA_CONFERMARE. L'utente può dichiarare `proposta` NON_APPLICABILE, nota che cita il messaggio.
3. Elencare in `documenti` i documenti dell'utente (`lettera_di_impegno`, `delibera_o_atto`, `piano_finanziario_o_di_business`, `documento_interno`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO; un impegno annunciato senza documento resta DICHIARATO.
4. Compilare `misure`, una per misura: `dimensione` (`finanziaria`, `istituzionale`, `tecnica`), `descrizione` (obbligatoria salvo PROPOSTA), `risultato_o_asset`, `responsabile`, `periodo` (come detto o scritto: «dopo M36», «dalla conclusione del progetto»; mai una data calcolata), `fonte_di_finanziamento` (come detta o scritta, con la provenienza: «come dichiarati dall'utente», «come scritto nella delibera»), `testo_letto` e `riferimento_fonte` se letta, `fonti_ids`, `documenti_ids`. Numeri: in una misura letta compaiono nel testo letto; in una misura dichiarata nella citazione «…» dell'utente. Nella scheda operativa c'è almeno una misura per dimensione, anche come casella PROPOSTA o NON_APPLICABILE. Stati: VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI (campi null salvo la descrizione, `fonti` con ciò che ciascun testo riporta), NON_APPLICABILE (per dichiarazione dell'utente), PROPOSTA. Mai MANCANTE.
5. Caselle PROPOSTA: solo `dimensione`, tutti i contenuti `null`, nota che dice che è una casella proposta da compilare o confermare; nessun testo letto, fonte o documento collegato. Una PROPOSTA non chiude la scheda e non si eleva per silenzio dell'utente.
6. Domande: al massimo 3, prima `progetto`, `organizzazione`. `resolves` come nella regola comune: dato aperto, documento citato e non fornito, fonte PROPOSTA, registro vuoto (`misure`), misura DICHIARATO solo chiedendone il testo o il documento («Può incollare la delibera sul finanziamento della manutenzione?»); mai una casella PROPOSTA né una voce chiusa da un testo letto.
7. Compilare con il [modello](references/sustainability-planner-template.md) (esempio con valori inventati: [example-sustainability-planner.json](references/example-sustainability-planner.json)) e validare dalla cartella della skill con `python3 scripts/validate_sustainability_planner.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome in `rinvii`: modello di business e di adozione dei risultati `eu-funding-business-model-designer`; replicabilità e scalabilità `eu-funding-replication-scaling`; analisi costi-benefici `eu-funding-cost-benefit-analysis`; obblighi successivi alla chiusura di un progetto finanziato `eu-funding-closure-manager`; sfruttamento dei risultati `eu-funding-dissemination-planner`; altri finanziamenti e cumulo `eu-funding-synergy-designer`. Finanziamenti nazionali, regionali o privati per dopo il progetto: `business-funding-skills` (solo il nome del repo).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: fonte di finanziamento futura data per acquisita; previsione di sostenibilità; stima dei costi o delle entrate dopo il progetto; misure aggiunte a memoria; giudizio sulla qualità del piano di sostenibilità; richiesta di segnare VERIFICATO una misura detta solo in chat o riferita da un terzo; garanzia di esito, punteggio previsto, probabilità di successo.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `progetto`, `organizzazione`, `misure`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/sustainability-planner-template.md). Accanto al JSON una sintesi leggibile: la tabella `misura | dimensione | risultato o bene | responsabile | periodo | fonte di finanziamento come detta o scritta | stato`, le caselle PROPOSTA da compilare, le fonti e i documenti da incollare, le domande, i rinvii, i rifiuti; nessuna previsione. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA (una delibera incollata è un documento VERIFICATO, non uno stato della scheda); PROPOSTA solo per le caselle vuote e per le fonti non incollate. Le dimensioni sono **etichette di lavoro**, non stati.

Regole: VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio), un testo incollato collegato e `riferimento_fonte`; DICHIARATO richiede una nota che cita il messaggio (con la citazione «…» se porta numeri o periodi); gli altri stati non noti richiedono una nota. Voce in CONFLITTO_FONTI: `examined` true, `source_ref` con entrambi i punti, `data_fonte` null, campi in conflitto null, i due testi in `fonti` ciascuno con la sua data; la skill non decide quale prevale e una domanda chiede quale testo fa fede.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `progetto` o `organizzazione` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; misure solo se già dichiarate dall'utente o lette in un testo fornito (nessuna casella PROPOSTA).
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: caselle PROPOSTA, misure da confermare, non verificabili o in conflitto, nessuna misura, documenti non esaminati, fonti non incollate (anche nessun testo incollato), domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO; una misura per dimensione; ogni misura VERIFICATO, DICHIARATO o NON_APPLICABILE; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa misure ordinate con i testi incollati e datati: non che i risultati resteranno in uso né che i finanziamenti arriveranno.

## Guardrail
- Punti del documento solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni una formula neutra («letto nella delibera incollata»).
- Formule ammesse perché non concludono: in `testo_letto` e `riportato` le parole del testo come sono (anche «delibera di inserire»); in `fonte_di_finanziamento` la fonte come detta o scritta, con la provenienza; nomi di organi («consiglio di amministrazione del consorzio»); nella nota di un dato DICHIARATO le parole dell'utente tra «…», anche con le sue previsioni; nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («fonte di finanziamento futura data per acquisita», «previsione di sostenibilità»), mai un valore.
- Domande: «deve/devono» solo con un verbo di perimetro («Quale progetto deve coprire la scheda di sostenibilità?»); le altre senza obbligo né giudizi.
- Formule rifiutate dal validatore (euristico): «finanziamento garantito», «fondi già acquisiti», «risorse certe»; «resterà operativo», «sarà sostenibile», «continuerà a essere finanziato»; «sostenibilità garantita»; «è economicamente sostenibile», «autosufficiente»; previsioni di tempi; numeri non presenti nel testo letto o nella citazione dell'utente; giudizi di qualità; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; campi come `sostenibilita_attesa`, `garantito`, `acquisito`, `autosufficienza`, `redditivita`, `copertura`, `previsione`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, misure lette con parole e punto o dichiarate con numeri nella citazione, una misura per dimensione, caselle PROPOSTA senza contenuto, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di finanziamenti dati per acquisiti, previsioni e giudizi. Non valuta la sostenibilità né verifica che i testi dicano quanto riportato.

## Fonti ufficiali di partenza
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home): accesso ai work programme e ai testi dei topic dei programmi a gestione diretta.

Le misure si leggono solo nei testi incollati dall'utente o si registrano come dichiarate; il portale è un punto di accesso.
