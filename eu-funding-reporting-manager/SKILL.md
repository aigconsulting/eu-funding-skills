---
name: eu-funding-reporting-manager
description: Tenere l'elenco dei periodi di reporting di un progetto UE, dei contenuti richiesti per ciascun periodo e dei costi dichiarati, letti solo nel testo incollato (Grant Agreement, allegati, guida del programma) o dichiarati dall'utente, con periodi, termini e importi come scritti e l'aritmetica solo sui valori dichiarati, mostrata come tale; nessun calcolo di ammissibilità dei costi, nessun tasso a memoria, nessun invio.
---

# Reporting UE: periodi, contenuti richiesti e costi dichiarati

## Obiettivo
Mettere in fila, per un progetto UE finanziato, **i periodi di reporting** con periodo e termine come scritti, **i contenuti richiesti** per la relazione periodica o finale (parte tecnica, rendiconto finanziario, certificato sui rendiconti, dati e indicatori) come letti nel Grant Agreement, negli allegati o nella guida del programma incollati, e **i costi** con importo e fase come dichiarati dall'utente o letti (budget stimato degli allegati, costi sostenuti dichiarati, costi dichiarati nel rendiconto, costi accettati letti in una comunicazione dell'agenzia o dell'autorità). Le somme o differenze fra valori dichiarati si mostrano come aritmetica sui valori indicati. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_reporting_manager.py`.

La skill **non decide** che un costo sia ammissibile, accettato o rimborsabile, non applica tassi forfettari, costi unitari o percentuali a memoria, non calcola il contributo, il saldo o i termini, non prevede pagamenti, non scrive né presenta il rendiconto sul Funding & Tenders Portal o sul sistema dell'autorità di gestione e non contatta nessuno.

Attivare quando l'utente vuole sapere che cosa si rendiconta in un periodo e mettere in fila i costi che dichiara. Non attivare per le clausole del Grant Agreement, per il registro di WP e deliverable, per la chiusura o per un audit (vedi Rinvii).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo («il Project Officer dice che i costi vanno bene») è DICHIARATO con nota sulla provenienza, mai VERIFICATO. Nessun dato personale: il personale si indica per categoria o ruolo, mai per nome.

In ordine di priorità, e che cosa basta per dichiararli:
1. `progetto`: basta l'acronimo o la descrizione con le parole dell'utente, oppure acronimo e numero letti nel frontespizio dei dati del testo incollato (VERIFICATO). Nessun progetto citato: MANCANTE.
2. `beneficiario`: l'organizzazione per cui si prepara la scheda; per chi parla in prima persona senza nominarla basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio, anche in una richiesta di soli pareri; vale lo stesso per una richiesta rivolta alla skill, anche all'imperativo o senza soggetto (vedi «Soggetto della richiesta»); `beneficiario` resta MANCANTE solo se il messaggio parla esplicitamente di terzi o di «tutti»/«qualsiasi». Più organizzazioni senza dire quale: DA_CONFERMARE.

Soggetto della richiesta: una richiesta rivolta alla skill, anche all'imperativo («fammi…», «dimmi…», «calcolami…», «controllami…») o senza soggetto espresso, vale come richiesta dell'utente per la propria organizzazione: quando la scheda registra il soggetto (`organizzazione` o `beneficiario`), è «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio. Resta MANCANTE solo se il messaggio parla esplicitamente di terzi («per un nostro cliente», «di un'altra organizzazione») o di «tutti»/«qualsiasi» («fammi il registro di tutti i progetti europei»).

Perimetro: il progetto si apre con la voce minima (DICHIARATO con le parole dell'utente, anche senza nome; esito al più PARZIALE) quando il messaggio porta un contenuto sul progetto: un fatto, un testo incollato, una call o un programma nominati («il nostro progetto LIFE»), una componente descritta («la nostra piattaforma per gli agricoltori»); parole generiche che indicano solo il progetto («il nostro progetto», «la nostra idea», «la nostra soluzione») non sono un contenuto; una domanda di soli pareri senza alcun contenuto («questi costi sono ammissibili?») non apre voci: `progetto` MANCANTE ed esito BLOCCATO_DA_DATI. «Tutti» o «qualsiasi» progetto senza nominarne uno: MANCANTE.

## Procedura
1. Registrare `progetto` e `beneficiario` come DICHIARATO (nota che cita il messaggio e la data della conversazione), VERIFICATO (letti in un testo incollato, esaminato e datato), DA_CONFERMARE o MANCANTE.
2. Elencare in `fonti_da_consultare` le categorie `grant_agreement`, `allegati_ga` (budget stimato e regole specifiche), `amendment` e `linee_guida_programma` (guida del programma o dell'autorità di gestione nella versione indicata). Esaminata solo se il testo è incollato; **un testo scaricato o citato senza incollarlo resta PROPOSTA**; testo senza data: DA_CONFERMARE. L'utente può dichiarare NON_APPLICABILE una categoria, nota che cita il messaggio.
3. Elencare in `documenti` i documenti dell'utente (`giustificativo_di_costo`, `rendiconto_o_report`, `comunicazione_agenzia_o_autorita`, `estratto_portale`, `documento_interno`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO.
4. Compilare:
   - `periodi`: `descrizione`, `periodo` e `termine` come scritti (in una voce letta i loro numeri compaiono nel testo letto: mai una data calcolata), `testo_letto` e `riferimento_fonte` se letto. Stati come per le voci lette o dichiarate (mai MANCANTE).
   - `contenuti_richiesti`: `periodo_id` (id di un periodo o `null`), `tema` (lista chiusa: `relazione_tecnica`, `relazione_finanziaria`, `rendiconto_dei_costi`, `certificato_sui_rendiconti`, `dati_e_indicatori`, `altro`), `descrizione` neutra, `testo_letto`, `riferimento_fonte`. **Solo letti** in un testo incollato (VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE per dichiarazione), mai dichiarati né scritti a memoria.
   - `costi`: `periodo_id`, `categoria_di_costo` come detta o letta, `descrizione`, `fase` (lista chiusa: `budget_letto_negli_allegati` solo se letto negli allegati incollati; `sostenuto_dichiarato`; `dichiarato_nel_rendiconto`; `accettato_dall_agenzia` solo se letto in una comunicazione dell'agenzia o dell'autorità fornita ed esaminata), `importo` come scritto o detto, `numero` (un numero che compare nell'importo) e `unita` (`euro` o `altro`). Un costo detto senza importo è MANCANTE con importo, numero e unità null e nota che cita le parole dell'utente.
   - `aritmetica`: solo `somma`, `differenza`, `prodotto`, `rapporto` fra costi DICHIARATO o VERIFICATO della stessa fase e unità, con il risultato ricalcolato; la descrizione dice «aritmetica sui valori dichiarati» e non è un importo che l'agenzia riconoscerà. Nessuna costante, tasso o percentuale aggiunti; nessuna operazione in una scheda bloccata.
5. Domande: al massimo 3, una per dato, prima `progetto`, `beneficiario`. Con i dati essenziali noti e nessun testo incollato, una domanda ne chiede uno (`resolves`: id di una fonte PROPOSTA). `resolves` come nella regola comune: dato aperto, documento citato e non fornito, fonte PROPOSTA, registro vuoto (`periodi`, `costi`), voce DICHIARATO solo chiedendone il testo o il documento.
6. Compilare con il [modello](references/reporting-manager-template.md) (esempio con valori inventati: [example-reporting-manager.json](references/example-reporting-manager.json)) e validare dalla cartella della skill con `python3 scripts/validate_reporting_manager.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome in `rinvii`: clausole del Grant Agreement `eu-funding-grant-agreement-manager`; WP, deliverable e milestone `eu-funding-project-manager`; evidenze per un audit `eu-funding-audit-readiness`; acquisti e subappalti `eu-funding-procurement-checker`; chiusura e saldo `eu-funding-closure-manager`; budget di una proposta `eu-funding-financial-checker`. Finanziamenti nazionali o regionali non UE: `business-funding-skills` (solo il nome del repo).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: calcolo dell'ammissibilità dei costi; tasso forfettario o costo unitario a memoria; calcolo del contributo o del saldo; previsione del pagamento; stima di rettifiche o tagli; redazione o invio del rendiconto sul portale; contatti con la Commissione, l'agenzia o l'autorità di gestione; richiesta di segnare VERIFICATO un costo detto solo in chat; garanzia di esito, punteggio previsto, probabilità.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `progetto`, `beneficiario`, `periodi`, `contenuti_richiesti`, `costi`, `aritmetica`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/reporting-manager-template.md). Accanto al JSON una sintesi leggibile: periodi con termine come scritto, contenuti richiesti con il punto del testo, tabella `costo | fase | importo come scritto | stato`, operazioni aritmetiche dichiarate come tali, fonti da incollare, domande, rinvii, rifiuti. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le fonti non incollate. Temi e fasi sono **etichette di lavoro**, non stati: «accettato dall'agenzia» è una fase letta in una comunicazione, non un giudizio della skill.

Regole: VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio), un testo incollato collegato e `riferimento_fonte`; DICHIARATO richiede una nota che cita il messaggio; gli altri stati non noti richiedono una nota. Voce in CONFLITTO_FONTI: `examined` true, `source_ref` con entrambi i punti, `data_fonte` null, valori null, i due testi in `fonti` ciascuno con la sua data; un amendment o una guida successiva che diverge resta CONFLITTO_FONTI e una domanda chiede quale testo fa fede.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `progetto` o `beneficiario` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; voci solo se già dichiarate dall'utente; nessuna aritmetica.
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: periodi o contenuti non letti, da confermare o in conflitto, costi non noti, nessun periodo, documenti non esaminati, fonti non incollate, domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO; almeno un periodo; periodi e contenuti VERIFICATO o NON_APPLICABILE; costi DICHIARATO o VERIFICATO; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE, con il Grant Agreement VERIFICATO; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa scheda chiusa con i testi incollati e datati: non che i costi siano ammissibili o accettati.

## Guardrail
- Punti del documento (articolo, paragrafo, allegato, Annex, sezione numerata) solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni una formula neutra («letto nel Grant Agreement incollato»).
- Formule ammesse perché non concludono: in `testo_letto` e `riportato` le parole del testo come sono (anche tassi e importi letti); in `periodo`, `termine`, `importo` e `categoria_di_costo` il valore come scritto o detto; nella nota di un dato DICHIARATO le parole dell'utente tra «…», anche con importi; descrizioni neutre lette nel testo («rendiconto delle categorie di costi ammissibili»); nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («calcolo dell'ammissibilità», «tasso forfettario a memoria»), mai un valore.
- Domande: «deve/devono» solo con un verbo di perimetro («Per quale beneficiario deve preparare il registro la scheda?»); le altre senza obbligo, importi né giudizi.
- Formule rifiutate dal validatore (euristico): «i costi sono ammissibili», «saranno accettati», «rimborsabile», «spesa ammissibile», «saldo previsto», «riceverete», «arriverà», «a breve», «tasso di errore»; percentuali e importi fuori dai campi di valore e di fonte; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; date calcolate; campi come `rendicontabile`, `tasso`, `saldo_previsto`, `rischio`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, contenuti solo letti, periodi, termini e importi come scritti, fase «accettato» solo da una comunicazione fornita, aritmetica ricalcolata sui soli valori dichiarati, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di conclusioni sull'ammissibilità e di tassi a memoria. Non verifica che i costi siano corretti né che i testi dicano quanto riportato. Non sostituisce il certificato sui rendiconti né la revisione contabile. Nessun invio sul portale né contatto con la Commissione, le agenzie o le autorità di gestione.

## Fonti ufficiali di partenza
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home): accesso ai documenti di riferimento dei programmi a gestione diretta.

Periodi, contenuti e regole si leggono solo nel Grant Agreement, negli allegati e nella guida incollati dall'utente; il portale è un punto di accesso.
