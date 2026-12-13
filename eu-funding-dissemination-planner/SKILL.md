---
name: eu-funding-dissemination-planner
description: Ordinare il piano di comunicazione, disseminazione e sfruttamento dei risultati di una proposta o di un progetto UE, con le azioni (pubblico, canale, periodo, responsabile, indicatore) solo come dichiarate dall'utente o lette nella proposta incollata e gli obblighi di visibilità e accesso aperto solo come letti nel Grant Agreement o nella call incollati; la skill può proporre caselle vuote per tipo di azione, mai KPI inventati, visibilità promessa né conclusioni sul rispetto degli obblighi.
---

# Comunicazione, disseminazione e sfruttamento di una proposta UE: piano

## Obiettivo
Mettere in fila, per una proposta o un progetto UE, **le azioni di comunicazione, disseminazione e sfruttamento** dei risultati, con il pubblico, il canale, il periodo, il responsabile e l'eventuale indicatore, **come dichiarate dall'utente o lette** nella proposta o nei documenti forniti, e **gli obblighi** di visibilità del finanziamento UE, di accesso aperto e di sfruttamento **solo come letti** nel Grant Agreement (o nel suo modello) e nella call incollati. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_dissemination_planner.py`.

La skill **può proporre la forma**: il tipo di azione e caselle PROPOSTA senza contenuto («azione di sfruttamento da indicare»). **Non inventa** azioni, pubblici, canali, periodi, responsabili né indicatori (nessun KPI con un numero non detto o non scritto); **non scrive obblighi a memoria**; non promette visibilità o partecipazione e non conclude che il piano rispetti gli obblighi letti.

Attivare quando l'utente vuole ordinare il piano di comunicazione, disseminazione e sfruttamento di una proposta o di un progetto UE. Non attivare per la proprietà intellettuale dei risultati, per la gestione dei dati, per il modello di business o per i percorsi d'impatto (vedi Rinvii).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo («il Project Officer ci ha detto che basta il logo») è DICHIARATO con nota sulla provenienza, mai VERIFICATO e mai registrato come obbligo finché il testo non è incollato. Nessun dato personale: responsabili come organizzazioni o ruoli.

In ordine di priorità, e che cosa basta per dichiararli:
1. `progetto`: basta l'acronimo o la descrizione della proposta o del progetto con le parole dell'utente, oppure il titolo letto nel testo incollato (VERIFICATO). Nessun progetto citato: MANCANTE.
2. `organizzazione`: l'organizzazione proponente o beneficiaria per cui si tiene la scheda; per chi parla in prima persona senza nominarla basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio, anche in una richiesta di soli pareri; vale lo stesso per una richiesta rivolta alla skill, anche all'imperativo o senza soggetto (vedi «Soggetto della richiesta»); `organizzazione` resta MANCANTE solo se il messaggio parla esplicitamente di terzi o di «tutti»/«qualsiasi».

Soggetto della richiesta: una richiesta rivolta alla skill, anche all'imperativo («fammi…», «dimmi…», «calcolami…», «controllami…») o senza soggetto espresso, vale come richiesta dell'utente per la propria organizzazione: quando la scheda registra il soggetto (`organizzazione` o `beneficiario`), è «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio. Resta MANCANTE solo se il messaggio parla esplicitamente di terzi («per un nostro cliente», «di un'altra organizzazione») o di «tutti»/«qualsiasi» («fammi il registro di tutti i progetti europei»).

Perimetro: il progetto si apre con la voce minima (DICHIARATO con le parole dell'utente, anche senza nome; esito al più PARZIALE) quando il messaggio porta un contenuto sul progetto: un fatto, un testo incollato, una call o un programma nominati («il nostro progetto LIFE»), una componente descritta («la nostra piattaforma per gli agricoltori»); parole generiche che indicano solo il progetto («il nostro progetto», «la nostra idea», «la nostra soluzione») non sono un contenuto; un'azione detta anche senza canale apre una voce DICHIARATO; una domanda di soli pareri senza alcun contenuto («quanta visibilità serve?») non apre voci: `progetto` MANCANTE ed esito BLOCCATO_DA_DATI. «Tutti» o «qualsiasi» progetto senza nominarne uno: MANCANTE.

## Procedura
1. Registrare `progetto` e `organizzazione` come DICHIARATO (nota che cita il messaggio e la data della conversazione), VERIFICATO (letti in un testo incollato, esaminato e datato), DA_CONFERMARE o MANCANTE.
2. Elencare in `fonti_da_consultare` le categorie `call_o_topic` (testo della call o del topic, o avviso dell'autorità di gestione), `grant_agreement` (Grant Agreement firmato o suo modello, con gli allegati, o convenzione di sovvenzione) e `proposta` (bozza o testo della proposta). Esaminata solo se il testo è incollato; **un testo scaricato o citato senza incollarlo resta PROPOSTA**; testo senza data: DA_CONFERMARE. L'utente può dichiarare NON_APPLICABILE una categoria, nota che cita il messaggio.
3. Elencare in `documenti` i documenti dell'utente (`piano_di_comunicazione_interno`, `accordo_di_consorzio`, `documento_interno`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO.
4. Compilare `obblighi` solo con quanto letto nel Grant Agreement o nella call incollati: `tema` (`visibilita_finanziamento_ue`, `open_access`, `sfruttamento_dei_risultati`, `altro`), `descrizione` come scritta, `testo_letto`, `riferimento_fonte`, `fonti_ids` (con una fonte `grant_agreement` o `call_o_topic` esaminata). Stati: VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE (per dichiarazione dell'utente). Mai DICHIARATO né scritti a memoria.
5. Compilare `azioni`, una per azione: `tipo` (`comunicazione`, `disseminazione`, `sfruttamento`), `descrizione` (obbligatoria salvo PROPOSTA), `pubblico`, `canale`, `periodo` (mesi di progetto come detti o scritti, mai convertiti in date), `responsabile`, `indicatore_dichiarato` (solo come detto o scritto, con i numeri nella citazione dell'utente o nel testo letto), `testo_letto` e `riferimento_fonte` se letta, `fonti_ids`, `documenti_ids`. Nella scheda operativa c'è almeno un'azione per tipo, anche come casella PROPOSTA o NON_APPLICABILE. Stati: VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI (campi null salvo la descrizione, `fonti` con ciò che ciascun testo riporta), NON_APPLICABILE, PROPOSTA. Mai MANCANTE.
6. Caselle PROPOSTA: solo `tipo`, tutti i contenuti `null`, nota che dice che è una casella proposta da compilare o confermare; nessun testo letto, fonte o documento collegato. Una PROPOSTA non chiude la scheda e non si eleva per silenzio dell'utente.
7. Domande: al massimo 3, prima `progetto`, `organizzazione`. `resolves` come nella regola comune: dato aperto, documento citato e non fornito, fonte PROPOSTA (per esempio il Grant Agreement da incollare per leggere gli obblighi), registro vuoto (`azioni`), azione DICHIARATO solo chiedendone il testo o il documento; mai una casella PROPOSTA né una voce chiusa da un testo letto.
8. Compilare con il [modello](references/dissemination-planner-template.md) (esempio con valori inventati: [example-dissemination-planner.json](references/example-dissemination-planner.json)) e validare dalla cartella della skill con `python3 scripts/validate_dissemination_planner.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome in `rinvii`: proprietà intellettuale e accesso ai risultati `eu-funding-ipr-manager`; gestione dei dati e accesso aperto ai dati `eu-funding-data-management`; modello di business e adozione dei risultati `eu-funding-business-model-designer`; percorsi d'impatto `eu-funding-impact-assessment`; portatori di interesse `eu-funding-stakeholder-analysis`; clausole del Grant Agreement `eu-funding-grant-agreement-manager`. Finanziamenti non UE: `business-funding-skills` (solo il nome del repo).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: KPI o indicatori inventati dalla skill; obblighi di visibilità o di accesso aperto scritti a memoria; conclusione sul rispetto degli obblighi; visibilità o partecipazione promesse; azioni aggiunte a memoria; giudizio sulla qualità del piano; richiesta di segnare VERIFICATO un'azione detta solo in chat o riferita da un terzo; garanzia di esito, punteggio previsto, probabilità di successo.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `progetto`, `organizzazione`, `obblighi`, `azioni`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/dissemination-planner-template.md). Accanto al JSON una sintesi leggibile: gli obblighi come letti, la tabella `azione | tipo | pubblico | canale | periodo | responsabile | indicatore come detto o scritto | stato`, le caselle PROPOSTA da compilare, le fonti da incollare, le domande, i rinvii, i rifiuti; nessuna conclusione sul rispetto degli obblighi. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le caselle vuote e per le fonti non incollate. Tipi e temi sono **etichette di lavoro**, non stati.

Regole: VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio), un testo incollato collegato e `riferimento_fonte`; DICHIARATO richiede una nota che cita il messaggio (con la citazione «…» se porta numeri o periodi); gli altri stati non noti richiedono una nota. Voce in CONFLITTO_FONTI: `examined` true, `source_ref` con entrambi i punti, `data_fonte` null, campi in conflitto null, i due testi in `fonti` ciascuno con la sua data; la skill non decide quale prevale e una domanda chiede quale testo fa fede.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `progetto` o `organizzazione` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; azioni solo se già dichiarate dall'utente o lette in un testo fornito (nessuna casella PROPOSTA).
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: caselle PROPOSTA, azioni od obblighi da confermare, non verificabili o in conflitto, nessuna azione, documenti non esaminati, fonti non incollate (anche nessun testo incollato), domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO; un'azione per tipo; ogni azione VERIFICATO, DICHIARATO o NON_APPLICABILE; obblighi VERIFICATO o NON_APPLICABILE; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa piano ordinato con i testi incollati e datati: non che il piano rispetti gli obblighi né che le azioni raggiungano il pubblico.

## Guardrail
- Punti del documento solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni una formula neutra («letto nel modello di Grant Agreement incollato»).
- Formule ammesse perché non concludono: in `testo_letto` e `riportato` le parole del testo come sono (anche «must display»); in `indicatore_dichiarato` e `periodo` i valori come detti o scritti («almeno 5 consorzi presenti», «M34»); nella nota di un dato DICHIARATO le parole dell'utente tra «…»; nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («KPI inventati», «conclusione sul rispetto degli obblighi»), mai un valore.
- Domande: «deve/devono» solo con un verbo di perimetro («Quale progetto deve coprire il piano di disseminazione?»); le altre senza obbligo né giudizi.
- Formule rifiutate dal validatore (euristico): «raggiungerà migliaia di persone», «coinvolgerà»; «ampia visibilità», «massima diffusione»; «visibilità garantita»; «obblighi rispettati», «obbligo assolto»; obblighi non letti nel Grant Agreement o nella call; numeri non presenti nel testo letto o nella citazione dell'utente; giudizi di qualità; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; campi come `kpi`, `reach`, `copertura`, `visualizzazioni`, `conformita`, `rispetto_obblighi`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, obblighi solo letti nel Grant Agreement o nella call, azioni lette con parole e punto o dichiarate con numeri nella citazione, un'azione per tipo, caselle PROPOSTA senza contenuto, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di KPI inventati, visibilità promessa e conclusioni sugli obblighi. Non verifica che il piano rispetti gli obblighi né che i testi dicano quanto riportato.

## Fonti ufficiali di partenza
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home): accesso ai modelli di Grant Agreement e ai documenti di riferimento dei programmi a gestione diretta.

Gli obblighi si leggono solo nei testi incollati dall'utente; il portale è un punto di accesso.
