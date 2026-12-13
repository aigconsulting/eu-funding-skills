---
name: eu-funding-project-intelligence
description: Registro dei progetti UE già finanziati come incollati dall'utente (schede CORDIS, KEEP, banche dati dei programmi o elenchi esportati) o da lui dichiarati, con titolo, identificativo, programma, periodo, contributo UE, costo totale e partecipanti come scritti o detti, con fonte e data. Nessun progetto, importo o partner a memoria, nessun benchmark, media o confronto di qualità.
---

# Progetti UE già finanziati: registro come incollato o dichiarato

## Obiettivo
Mettere in fila, per un tema, una call o un programma indicati dall'utente, **i progetti UE già finanziati** che l'utente incolla (schede CORDIS, KEEP, banche dati dei programmi come quella dei progetti LIFE, pagine del Funding & Tenders Portal, elenchi esportati) o che nomina lui stesso, con **titolo o acronimo, identificativo, programma, periodo, contributo UE, costo totale e partecipanti come scritti o detti**, ciascuno con la sua fonte e la sua data. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_project_intelligence.py`.

La skill **non** cerca progetti per conto proprio e **non** li aggiunge a memoria, **non** completa importi o partner, **non** confronta i progetti per qualità, successo o somiglianza con la proposta dell'utente, **non** calcola medie o benchmark e **non** ricava «fattori di successo» o probabilità di finanziamento da un elenco di progetti vincitori.

Attivare quando l'utente vuole ordinare i progetti già finanziati che ha trovato su un tema. Non attivare per la ricerca di call aperte, per lo stato dell'arte tecnico o per la scelta dei partner (vedi Rinvii).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo («il NCP ci ha detto che quel progetto ha preso 5 milioni») è DICHIARATO con nota sulla provenienza, mai VERIFICATO. Nessun dato personale: partecipanti come organizzazioni, persone (per esempio i referenti delle schede) per ruolo e senza contatti.

In ordine di priorità, e che cosa basta per dichiararli:
1. `perimetro`: il tema, la call, il topic o il programma su cui l'utente raccoglie i progetti, con le sue parole (DICHIARATO). Nessun tema indicato: MANCANTE.
2. `organizzazione`: l'organizzazione per cui si tiene il registro; per chi parla in prima persona senza nominarla basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio, anche in una richiesta di soli pareri; vale lo stesso per una richiesta rivolta alla skill, anche all'imperativo o senza soggetto (vedi «Soggetto della richiesta»); `organizzazione` resta MANCANTE solo se il messaggio parla esplicitamente di terzi o di «tutti»/«qualsiasi».

Soggetto della richiesta: una richiesta rivolta alla skill, anche all'imperativo («fammi…», «dimmi…», «calcolami…», «controllami…») o senza soggetto espresso, vale come richiesta dell'utente per la propria organizzazione: quando la scheda registra il soggetto (`organizzazione` o `beneficiario`), è «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio. Resta MANCANTE solo se il messaggio parla esplicitamente di terzi («per un nostro cliente», «di un'altra organizzazione») o di «tutti»/«qualsiasi» («fammi il registro di tutti i progetti europei»).

Perimetro: una scheda incollata apre la voce del suo progetto; un progetto nominato dall'utente apre una voce DICHIARATO con la sua citazione; un tema detto anche in poche parole («il riuso delle acque in agricoltura») apre `perimetro` DICHIARATO; una domanda di soli pareri senza alcun contenuto («quali progetti hanno vinto?») non apre voci: `perimetro` MANCANTE ed esito BLOCCATO_DA_DATI. «Tutti i progetti» o «qualsiasi programma» senza un tema: `perimetro` MANCANTE.

## Procedura
1. Registrare `perimetro` e `organizzazione` come DICHIARATO (nota che cita il messaggio e la data della conversazione), DA_CONFERMARE o MANCANTE.
2. Elencare in `fonti_da_consultare` le categorie `scheda_progetto_finanziato` (una voce per ogni scheda: CORDIS, KEEP, banca dati del programma, pagina del portale) e `call_o_topic` (la call su cui l'utente lavora, se c'è). Esaminata solo se il testo è incollato; **una scheda scaricata, consultata o citata senza incollarla resta PROPOSTA**; scheda senza data (per esempio senza «ultimo aggiornamento»): DA_CONFERMARE, oppure data di consultazione con nota che lo dice. L'utente può dichiarare NON_APPLICABILE la call («non abbiamo ancora scelto una call»), nota che cita il messaggio: la skill non lo deduce.
3. Elencare in `documenti` i documenti dell'utente (`elenco_esportato`, `documento_interno`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO.
4. Compilare `progetti`, uno per progetto: `titolo_o_acronimo` (obbligatorio), `identificativo`, `programma`, `periodo`, `contributo_ue`, `costo_totale`, `partecipanti` (organizzazioni) come scritti o detti, `sintesi` neutra, `testo_letto` e `riferimento_fonte` se letto. Un progetto letto si legge nella scheda incollata (fonte `scheda_progetto_finanziato` esaminata) o nell'elenco esportato fornito: i suoi numeri compaiono nel testo letto. Un progetto dichiarato cita tra «…» le parole dell'utente e i suoi numeri compaiono nella citazione. Stati: VERIFICATO, DICHIARATO (resta aperto finché non si legge la scheda), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI (due schede o una scheda e un elenco divergono: null solo i campi che divergono, ciò che ciascuno riporta in `fonti`), NON_APPLICABILE. Mai MANCANTE né PROPOSTA: la skill non aggiunge progetti.
5. Domande: al massimo 3, prima `perimetro`, `organizzazione`. Con i dati essenziali noti e nessuna scheda incollata, una domanda ne chiede una (`resolves`: id di una fonte PROPOSTA). `resolves` come nella regola comune: dato aperto, documento citato e non fornito, fonte PROPOSTA, registro vuoto (`progetti`), progetto DICHIARATO solo chiedendone la scheda; mai una voce chiusa.
6. Compilare con il [modello](references/project-intelligence-template.md) (esempio con valori inventati: [example-project-intelligence.json](references/example-project-intelligence.json)) e validare dalla cartella della skill con `python3 scripts/validate_project_intelligence.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome in `rinvii`: ricerca di call aperte `eu-funding-call-finder`; scelta del programma `eu-funding-programme-finder`; stato dell'arte tecnico e TRL `eu-funding-innovation-assessment`; partenariato e candidati partner `eu-funding-partnership-designer`; altri finanziamenti dello stesso progetto e doppio finanziamento `eu-funding-synergy-designer`. Finanziamenti non UE: `business-funding-skills` (solo il nome del repo). Ricerche nelle banche dati per conto dell'utente: in `not_covered` (l'utente consulta i portali e incolla le schede).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: progetti, importi o partner a memoria; calcolo di medie o di benchmark; confronto di qualità fra progetti; fattori di successo ricavati dai vincitori; giudizio di somiglianza con la proposta dell'utente; richiesta di segnare VERIFICATO un progetto detto solo in chat o riferito da un terzo; garanzia di esito, punteggio previsto, probabilità di successo.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `perimetro`, `organizzazione`, `progetti`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/project-intelligence-template.md). Accanto al JSON una sintesi leggibile: la tabella `progetto | identificativo | programma | periodo | contributo UE | costo totale | partecipanti | fonte e data | stato`, con i valori come scritti o detti, le schede da incollare, le domande, i rinvii, i rifiuti; nessuna colonna di punteggio, somiglianza, qualità o media. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le fonti non incollate.

VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data della scheda, non del messaggio), una scheda incollata o un documento fornito collegato e `riferimento_fonte`; DICHIARATO richiede una nota che cita il messaggio con le parole dell'utente tra «…»; gli altri stati non noti richiedono una nota. Voce in CONFLITTO_FONTI (forma unica): restano compilati i campi che identificano la voce (nome, descrizione, titolo, codice, tipo); vanno a null solo i campi di valore che divergono fra i due testi; `examined` true, `testo_letto` null, `source_ref` (e `riferimento_fonte`, se compilato) con entrambi i punti, `data_fonte` null; i due testi in `fonti`, ciascuno con la sua data, e fra le fonti o i documenti della scheda, dove restano ciascuno VERIFICATO con la sua data (anche due testi della stessa categoria: bando e rettifica, topic e corrigendum); la skill non decide quale prevale (anche per una scheda aggiornata dopo) e una domanda chiede quale testo fa fede. Voce NON_APPLICABILE (per dichiarazione dell'utente, mai dedotta): lo stato lo dà la dichiarazione, con nota che cita il messaggio; se la voce è letta nel testo incollato restano `examined` true, `source_ref`, `data_fonte`, `testo_letto` e `riferimento_fonte`; vanno a null i soli campi di valore, mentre i campi che identificano la voce (nome, descrizione, titolo, codice, tipo) restano compilati.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `perimetro` o `organizzazione` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; progetti solo se già letti o dichiarati.
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: nessun progetto, progetti dichiarati e non letti, da confermare o in conflitto, documenti non esaminati, schede non incollate (anche nessuna), domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO; almeno un progetto; progetti VERIFICATO o NON_APPLICABILE; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE, con almeno una scheda VERIFICATO; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa registro chiuso con le schede incollate e datate: **non** che comprenda tutti i progetti del tema né che dica qualcosa sulle probabilità della proposta.

## Guardrail
- Punti del documento (riquadro, sezione, pagina) solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni una formula neutra («letto nella scheda incollata»).
- Formule ammesse perché non concludono: in `testo_letto` e `riportato` le parole della scheda come sono (anche «successful pilot»); nei campi del progetto il valore come scritto o detto (anche importi e date); nella nota di un dato DICHIARATO le parole dell'utente tra «…»; sintesi neutre («riuso delle acque reflue depurate per l'irrigazione, come scritto nella scheda»); nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («calcolo di medie o di benchmark», «confronto di qualità fra progetti»), mai un valore.
- Domande: «deve/devono» solo con un verbo di perimetro («Su quale tema deve essere preparato il registro?»); le altre senza obbligo né giudizi.
- Formule rifiutate dal validatore (euristico): «benchmark», «best practice», «progetto di successo», «fattori di successo», «il più innovativo», «migliori progetti», «media dei contributi», «in media», «simile al vostro progetto», «da imitare»; giudizi di qualità; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; importi e percentuali fuori dai campi di valore e di fonte; campi come `benchmark`, `confronto`, `qualita`, `successo`, `similarita`, `media_`, `classifica`, `lezioni`, `esito`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, progetti letti solo in schede incollate o elenchi forniti con i campi come scritti, progetti dichiarati con la citazione dell'utente, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di benchmark, medie e confronti di qualità. Non verifica che il registro comprenda tutti i progetti del tema, che le schede siano aggiornate né che dicano quanto riportato. Nessun accesso a banche dati o portali.

## Fonti ufficiali di partenza
- [CORDIS](https://cordis.europa.eu/projects): schede dei progetti dei programmi quadro di ricerca e innovazione.
- [KEEP](https://keep.eu/): schede dei progetti di cooperazione territoriale europea.
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home): risultati e progetti dei programmi a gestione diretta.

I progetti si leggono solo nelle schede incollate dall'utente; i portali sono punti di accesso.
