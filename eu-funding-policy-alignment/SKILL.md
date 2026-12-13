---
name: eu-funding-policy-alignment
description: Registro delle politiche e priorità UE citate nella call, nel work programme o nei documenti politici incollati, con il passaggio del progetto che l'utente o la proposta incollata vi collegano (sezione e passaggio come detti o scritti) e caselle PROPOSTA vuote per i collegamenti da indicare. Nessuna politica o target UE a memoria, nessun giudizio di «forte allineamento» né sul contributo del progetto.
---

# Allineamento alle politiche UE: politiche lette e passaggi del progetto collegati

## Obiettivo
Mettere in fila, per una proposta o un progetto UE, **le politiche e le priorità UE** (strategie, obiettivi, priorità di programma o di destinazione) **come citate** nei testi che l'utente incolla: il topic o la call, il work programme, il documento politico (comunicazione, strategia, regolamento). Accanto a ciascuna, **il passaggio del progetto** che l'utente o la proposta incollata vi collegano, con la sezione e le parole come dette o scritte. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_policy_alignment.py`.

La skill propone solo la struttura: per una politica letta senza passaggio collegato apre una casella PROPOSTA vuota da compilare. **Non** aggiunge politiche, obiettivi o target UE a memoria, **non** giudica il grado di allineamento («forte», «pieno», «diretto»), **non** dice che il progetto contribuisca in modo rilevante né che risponda a una priorità e **non** trasforma un allineamento in ammissibilità.

Attivare quando l'utente vuole documentare il legame fra la propria proposta e le politiche citate nei testi della call o in documenti politici incollati. Non attivare per la scelta del programma, per la lettura della gerarchia delle fonti o per i percorsi d'impatto (vedi Rinvii).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo («il National Contact Point ci ha detto che siamo allineati») è DICHIARATO con nota sulla provenienza, mai VERIFICATO. Nessun dato personale: persone per ruolo, enti come organizzazioni.

In ordine di priorità, e che cosa basta per dichiararli:
1. `progetto`: basta l'acronimo o la descrizione della proposta o del progetto con le parole dell'utente, oppure il titolo letto nel testo incollato (VERIFICATO). Nessun progetto citato: MANCANTE.
2. `organizzazione`: l'organizzazione proponente o beneficiaria; per chi parla in prima persona senza nominarla basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio, anche in una richiesta di soli pareri; vale lo stesso per una richiesta rivolta alla skill, anche all'imperativo o senza soggetto (vedi «Soggetto della richiesta»); `organizzazione` resta MANCANTE solo se il messaggio parla esplicitamente di terzi o di «tutti»/«qualsiasi».

Soggetto della richiesta: una richiesta rivolta alla skill, anche all'imperativo («fammi…», «dimmi…», «calcolami…», «controllami…») o senza soggetto espresso, vale come richiesta dell'utente per la propria organizzazione: quando la scheda registra il soggetto (`organizzazione` o `beneficiario`), è «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio. Resta MANCANTE solo se il messaggio parla esplicitamente di terzi («per un nostro cliente», «di un'altra organizzazione») o di «tutti»/«qualsiasi» («fammi il registro di tutti i progetti europei»).

Perimetro: il progetto si apre con la voce minima (DICHIARATO con le parole dell'utente, anche senza nome; esito al più PARZIALE) quando il messaggio porta un contenuto sul progetto: un fatto, un testo incollato, una call o un programma nominati («il nostro progetto LIFE»), una componente descritta («la nostra piattaforma per gli agricoltori»); parole generiche che indicano solo il progetto («il nostro progetto», «la nostra idea», «la nostra soluzione») non sono un contenuto; un passaggio collegato dall'utente a una politica letta apre un collegamento DICHIARATO; una domanda di soli pareri senza alcun contenuto («siamo allineati al Green Deal?») non apre voci: `progetto` MANCANTE ed esito BLOCCATO_DA_DATI. «Tutte» le politiche o «qualsiasi» priorità senza un testo incollato: nessuna voce, domanda che chiede il testo.

## Procedura
1. Registrare `progetto` e `organizzazione` come DICHIARATO (nota che cita il messaggio e la data della conversazione), VERIFICATO (letti in un testo incollato, esaminato e datato), DA_CONFERMARE o MANCANTE.
2. Elencare in `fonti_da_consultare` le categorie `call_o_topic`, `work_programme`, `documento_politico` (strategia, comunicazione, regolamento o altro atto citato) e `proposta`. Esaminata solo se il testo è incollato; **un testo scaricato o citato senza incollarlo resta PROPOSTA**; testo senza data: DA_CONFERMARE. L'utente può dichiarare NON_APPLICABILE una categoria («usiamo solo il topic»), nota che cita il messaggio: la skill non lo deduce.
3. Elencare in `documenti` i documenti dell'utente (`strategia_territoriale`, `documento_interno`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO.
4. Compilare `politiche` **solo** con ciò che si legge nella call, nel work programme o nel documento politico incollati (`fonti_ids` con una di queste fonti esaminata): `nome` come scritto, `descrizione` neutra (i numeri compaiono nel testo letto: nessun target a memoria), `testo_letto`, `riferimento_fonte`. Stati: VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE (per dichiarazione dell'utente). Mai DICHIARATO né a memoria; una politica citata solo nella proposta non entra nel registro (si chiede il testo che la cita). Con la call, il work programme o il documento politico esaminati, almeno una politica.
5. Compilare `collegamenti`, almeno uno per ogni politica letta nella scheda operativa: `politica_id`, `sezione` e `passaggio` (le parole del progetto) come detti o scritti, `testo_letto` e `riferimento_fonte` se letti nella proposta. Stati: VERIFICATO (letto nella proposta incollata), DICHIARATO (l'utente collega il passaggio: chiude la voce), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE, PROPOSTA (casella vuota: solo `politica_id`, sezione e passaggio `null`). Un collegamento dichiarato o letto riporta il passaggio; il collegamento è dell'utente o del testo, non un giudizio della skill.
6. Domande: al massimo 3, prima `progetto`, `organizzazione`. Con i dati essenziali noti e nessun testo incollato, una domanda ne chiede uno (`resolves`: id di una fonte PROPOSTA). `resolves` come nella regola comune: dato aperto, documento citato e non fornito, fonte PROPOSTA, registro vuoto (`politiche`, `collegamenti`), voce DICHIARATO solo chiedendone il testo o il documento; mai una casella PROPOSTA né una voce chiusa.
7. Compilare con il [modello](references/policy-alignment-template.md) (esempio con valori inventati: [example-policy-alignment.json](references/example-policy-alignment.json)) e validare dalla cartella della skill con `python3 scripts/validate_policy_alignment.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome in `rinvii`: gerarchia fra atti, strategie, work programme e topic `eu-funding-hierarchy`; quadro istituzionale `eu-institutional-framework`; scelta del programma `eu-funding-programme-finder`; percorsi d'impatto richiesti dal topic `eu-funding-impact-assessment`; principio DNSH `eu-funding-dnsh-checker`; redazione della sezione della proposta `eu-funding-proposal-drafter`. Finanziamenti non UE: `business-funding-skills` (solo il nome del repo). Interpretazione degli atti politici: in `not_covered` (consulente, National Contact Point).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: giudizio sul grado di allineamento; politica o target UE a memoria; giudizio sul contributo del progetto alle politiche; collegamento fra politica e progetto deciso dalla skill; allineamento presentato come ammissibilità; richiesta di segnare VERIFICATO un collegamento detto solo in chat o riferito da un terzo; garanzia di esito, punteggio previsto, probabilità di successo.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `progetto`, `organizzazione`, `politiche`, `collegamenti`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/policy-alignment-template.md). Accanto al JSON una sintesi leggibile: la tabella `politica come scritta | fonte e punto | passaggio del progetto (sezione) | chi lo collega | stato`, le caselle PROPOSTA da compilare, le fonti da incollare, le domande, i rinvii, i rifiuti; nessuna colonna di grado o tipo di allineamento. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le caselle di collegamento vuote e per le fonti non incollate.

VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio), un testo incollato o un documento fornito collegato e `riferimento_fonte`; in una voce letta i numeri compaiono nel testo letto (per la sezione anche nel punto); DICHIARATO richiede una nota che cita il messaggio (con la citazione «…» se porta numeri); gli altri stati non noti richiedono una nota. Voce in CONFLITTO_FONTI: `examined` true, `source_ref` con entrambi i punti, `data_fonte` null, sezione e passaggio null, i due testi in `fonti` ciascuno con la sua data; la skill non decide quale prevale (anche per una versione successiva) e una domanda chiede quale testo fa fede.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `progetto` o `organizzazione` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; politiche e collegamenti solo se già letti o dichiarati (nessuna PROPOSTA).
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: nessuna politica letta, politiche da confermare o in conflitto, politiche senza un passaggio collegato e chiuso, caselle PROPOSTA, documenti non esaminati, fonti non incollate (anche nessun testo incollato), domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO; almeno una politica; politiche VERIFICATO o NON_APPLICABILE; ogni politica con un collegamento VERIFICATO, DICHIARATO o NON_APPLICABILE; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa registro chiuso con i testi incollati e datati: **non** che il progetto sia allineato né ammissibile.

## Guardrail
- Punti del documento (sezione, articolo, paragrafo, Annex) solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni una formula neutra («letto nel topic incollato»).
- Formule ammesse perché non concludono: in `testo_letto` e `riportato` le parole del testo come sono (anche «Projects are expected to contribute to…»); in `nome`, `sezione` e `passaggio` il valore come scritto o detto; nella nota di un dato DICHIARATO le parole dell'utente tra «…»; descrizioni neutre («priorità sull'adattamento delle città, come scritta nella strategia»); nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («giudizio sul grado di allineamento», «politica o target UE a memoria»), mai un valore.
- Domande: «deve/devono» solo con un verbo di perimetro («Quale proposta deve coprire il registro?»); le altre senza obbligo né giudizi.
- Formule rifiutate dal validatore (euristico): «forte allineamento», «allineamento diretto», «pienamente allineato», «il progetto è coerente con», «contribuisce in modo significativo», «contributo rilevante», «risponde pienamente alle priorità»; giudizi di qualità; effetti promessi al futuro fuori dalle citazioni; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; importi e percentuali fuori dai campi di valore e di fonte; campi come `grado_allineamento`, `coerenza`, `forza`, `pertinenza`, `esito`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, politiche solo lette nella call, nel work programme o nel documento politico con nome e descrizione come scritti, ogni politica collegata ad almeno un passaggio, collegamenti con sezione e passaggio come detti o scritti, caselle PROPOSTA vuote, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di giudizi di allineamento e di contributo. Non verifica che il registro comprenda tutte le politiche citate, che un passaggio contribuisca davvero a una politica, che un documento politico sia vigente né che i testi dicano quanto riportato.

## Fonti ufficiali di partenza
- [EUR-Lex](https://eur-lex.europa.eu/): testi degli atti e delle comunicazioni, da incollare se l'utente li usa.
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home): accesso ai work programme e ai topic.

Le politiche si leggono solo nei testi incollati dall'utente; i portali sono punti di accesso.
