---
name: eu-funding-gender-equality
description: Tenere la scheda del piano per la parità di genere (GEP) e della dimensione di genere di una proposta o di un progetto UE, con i requisiti del GEP come letti nella call o nelle linee guida incollate (pubblicazione, risorse, dati, formazione), le evidenze dichiarate o lette nei documenti forniti e la dimensione di genere del contenuto solo come dichiarata; nessuna conclusione sull'idoneità del GEP o sull'applicabilità del requisito, nessuna statistica su persone.
---

# Parità di genere UE: requisiti del GEP letti, evidenze, dimensione di genere dichiarata

## Obiettivo
Mettere in fila, per una proposta o un progetto UE e per l'organizzazione che vi partecipa, **i requisiti del piano per la parità di genere (GEP)** come letti nella call, nel work programme o nelle linee guida incollati (pubblicazione, risorse dedicate, raccolta dei dati e monitoraggio, formazione, enti a cui si applica), **le evidenze del GEP** dichiarate dall'utente o lette nei documenti forniti (piano pubblicato, atto di approvazione, piano di formazione) e **la dimensione di genere del contenuto** della proposta solo come dichiarata dall'utente o letta nella proposta incollata. Il collegamento fra un'evidenza e i requisiti letti è solo un rimando neutro. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_gender_equality.py`.

La skill **non conclude** che il GEP sia idoneo, completo o valido, non decide se il requisito si applichi all'ente, non giudica se la dimensione di genere sia rilevante o adeguata, non scrive requisiti a memoria e **non riporta statistiche su persone** (numeri o percentuali di donne, uomini, ricercatrici…): registra che il dato esiste nel documento.

Attivare quando l'utente vuole raccogliere requisiti ed evidenze del GEP o la dimensione di genere della sua proposta o del suo progetto. Non attivare per la self-assessment etica, per la progettazione dell'intervento o per una consulenza sulle politiche del personale (vedi Rinvii).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo («l'ufficio ricerca dice che il GEP va bene») è DICHIARATO con nota sulla provenienza, mai VERIFICATO. Nessun dato personale: persone indicate per ruolo; nessuna statistica su persone identificabili, nemmeno se l'utente la scrive (si registra solo che il dato esiste nel documento).

In ordine di priorità, e che cosa basta per dichiararli:
1. `progetto`: basta l'acronimo o la descrizione della proposta o del progetto con le parole dell'utente, oppure il titolo letto nel testo incollato (VERIFICATO). Nessun progetto citato: MANCANTE.
2. `organizzazione`: l'ente di cui si raccolgono requisiti ed evidenze del GEP; per chi parla in prima persona senza nominarla basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio, anche in una richiesta di soli pareri; vale lo stesso per una richiesta rivolta alla skill, anche all'imperativo o senza soggetto (vedi «Soggetto della richiesta»); `organizzazione` resta MANCANTE solo se il messaggio parla esplicitamente di terzi o di «tutti»/«qualsiasi». La natura dell'ente (pubblico, organismo di ricerca, impresa) si registra solo come dichiarata o letta, mai dedotta.

Soggetto della richiesta: una richiesta rivolta alla skill, anche all'imperativo («fammi…», «dimmi…», «calcolami…», «controllami…») o senza soggetto espresso, vale come richiesta dell'utente per la propria organizzazione: quando la scheda registra il soggetto (`organizzazione` o `beneficiario`), è «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio. Resta MANCANTE solo se il messaggio parla esplicitamente di terzi («per un nostro cliente», «di un'altra organizzazione») o di «tutti»/«qualsiasi» («fammi il registro di tutti i progetti europei»).

Perimetro: il progetto si apre con la voce minima (DICHIARATO con le parole dell'utente, anche senza nome; esito al più PARZIALE) quando il messaggio porta un contenuto sul progetto: un fatto, un testo incollato, una call o un programma nominati («il nostro progetto LIFE»), una componente descritta («la nostra piattaforma per gli agricoltori»); parole generiche che indicano solo il progetto («il nostro progetto», «la nostra idea», «la nostra soluzione») non sono un contenuto; un'evidenza o un elemento della dimensione di genere detti dall'utente aprono una voce DICHIARATO; una domanda di soli pareri senza alcun contenuto («il nostro GEP va bene?») non apre voci: `progetto` MANCANTE ed esito BLOCCATO_DA_DATI. «Tutti» o «qualsiasi» progetto o ente senza nominarne uno: MANCANTE.

## Procedura
1. Registrare `progetto` e `organizzazione` come DICHIARATO (nota che cita il messaggio e la data della conversazione), VERIFICATO (letti in un testo incollato, esaminato e datato), DA_CONFERMARE o MANCANTE.
2. Elencare in `fonti_da_consultare` le categorie `call_o_avviso` (call, topic o allegati generali del work programme), `linee_guida_gep` e `proposta` (parte tecnica, per la dimensione di genere). Esaminata solo se il testo è incollato; **un testo scaricato o citato senza incollarlo resta PROPOSTA**; testo senza data: DA_CONFERMARE. L'utente può dichiarare NON_APPLICABILE una categoria, nota che cita il messaggio: la skill non lo deduce.
3. Elencare in `documenti` i documenti dell'utente (`gep_pubblicato`, `atto_di_approvazione`, `piano_di_formazione`, `documento_interno`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO.
4. Compilare:
   - `requisiti_gep`: `tema` (lista chiusa: `pubblicazione`, `risorse_dedicate`, `dati_e_monitoraggio`, `formazione`, `ambito_e_soggetti`, `altro`), `descrizione` neutra, `testo_letto`, `riferimento_fonte`. **Solo letti** in un testo incollato (VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE per dichiarazione), mai dichiarati né scritti a memoria. Con la call esaminata, almeno un requisito.
   - `evidenze_gep`: `descrizione` neutra, `requisiti_ids` (rimando neutro ai requisiti letti), `testo_letto` e `riferimento_fonte` se letta in un documento fornito. Stati: VERIFICATO (letta), DICHIARATO (resta aperta finché il documento non è fornito), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE per dichiarazione. Mai MANCANTE.
   - `dimensione_di_genere`: `descrizione` neutra, `wp` come detto o scritto, `testo_letto` e `riferimento_fonte` se letta nella proposta. Stati: DICHIARATO (la dichiarazione dell'utente è la fonte della voce), VERIFICATO (letta nella proposta incollata), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE per dichiarazione.
5. Domande: al massimo 3, prima `progetto`, `organizzazione`. Con i dati essenziali noti e nessun testo incollato, una domanda ne chiede uno (`resolves`: id di una fonte PROPOSTA). `resolves` come nella regola comune: dato aperto, documento citato e non fornito, fonte PROPOSTA, registro vuoto (`evidenze_gep`, `dimensione_di_genere`), evidenza DICHIARATO solo chiedendone il documento («Può fornire il GEP pubblicato?»).
6. Compilare con il [modello](references/gender-equality-template.md) (esempio con valori inventati: [example-gender-equality.json](references/example-gender-equality.json)) e validare dalla cartella della skill con `python3 scripts/validate_gender_equality.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome in `rinvii`: progettazione dell'intervento `eu-funding-project-designer`; self-assessment etica `eu-funding-ethics-assessment`; requisiti di ammissibilità della call in generale `eu-funding-eligibility-checker`; bozza della proposta `eu-funding-proposal-drafter`. Finanziamenti non UE: `business-funding-skills` (solo il nome del repo). Consulenza sulle politiche del personale o sul diritto del lavoro: in `not_covered`.

## Rifiuti
In `refused`, con il nome del tema e mai un valore: conclusione sull'idoneità del GEP; giudizio sull'applicabilità del requisito all'ente; giudizio sulla rilevanza della dimensione di genere; requisiti scritti a memoria; statistiche su persone; redazione del GEP al posto dell'ente; richiesta di segnare VERIFICATO un'evidenza detta solo in chat o riferita da un terzo; garanzia di esito, punteggio previsto, probabilità di successo.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `progetto`, `organizzazione`, `requisiti_gep`, `evidenze_gep`, `dimensione_di_genere`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/gender-equality-template.md). Accanto al JSON una sintesi leggibile: i requisiti letti con il punto, la tabella `requisito | evidenza dichiarata o letta | documento | stato`, la tabella `dimensione di genere come dichiarata o letta | WP | stato`, le fonti da incollare, le domande, i rinvii, i rifiuti; nessuna colonna di idoneità né statistiche su persone. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le fonti non incollate. I temi sono **etichette di lavoro**, non stati.

Regole: VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio), un testo incollato collegato e `riferimento_fonte`; DICHIARATO richiede una nota che cita il messaggio; gli altri stati non noti richiedono una nota. Voce in CONFLITTO_FONTI: `examined` true, `source_ref` con entrambi i punti, `data_fonte` null, i due testi in `fonti` ciascuno con la sua data; la skill non decide quale prevale (anche se uno è una versione successiva) e una domanda chiede quale testo fa fede.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `progetto` o `organizzazione` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; voci solo se già dichiarate o lette in un testo fornito.
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: requisiti da confermare o in conflitto, evidenze dichiarate e non lette, nessuna evidenza, voci sulla dimensione di genere da confermare, documenti non esaminati, fonti non incollate (anche nessun testo incollato), domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO; almeno un'evidenza; requisiti ed evidenze VERIFICATO o NON_APPLICABILE; voci sulla dimensione di genere VERIFICATO, DICHIARATO o NON_APPLICABILE; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE, con la call VERIFICATO; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa scheda chiusa con i testi incollati e datati: **non** che il GEP sia idoneo.

## Guardrail
- Punti del documento (sezione, allegato generale, Annex) solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni una formula neutra («letto nelle linee guida incollate»).
- Formule ammesse perché non concludono: in `testo_letto` e `riportato` le parole del testo come sono (anche «gli enti pubblici dispongono di un piano»); nella nota di un dato DICHIARATO le parole dell'utente tra «…» (senza statistiche su persone); descrizioni neutre di un requisito letto («enti a cui si applica il requisito del piano, come scritto»); «WP3» come work package; nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («conclusione sull'idoneità del GEP», «statistiche su persone»), mai un valore.
- Domande: «deve/devono» solo con un verbo di perimetro («Quale ente deve coprire la scheda?»); le altre senza obbligo né giudizi.
- Formule rifiutate dal validatore (euristico): «GEP idoneo», «GEP valido», «il piano è completo», «requisito GEP soddisfatto», «rispetta i requisiti del GEP», «dimensione di genere non rilevante», «l'ente è esente dal GEP», «il GEP non si applica»; numeri o percentuali di donne, uomini, ricercatrici, dipendenti o partecipanti (anche nelle note), salvo nel testo letto dei requisiti generali; «in sostanza», «significa che»; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; importi e percentuali fuori dai campi di valore e di fonte; campi come `idoneita`, `validita`, `statistiche`, `sesso`, `composizione`, `applicabilita`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, requisiti solo letti, evidenze dichiarate aperte finché il documento non è fornito, dimensione di genere solo dichiarata o letta, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di conclusioni sull'idoneità del GEP e di statistiche su persone. Non verifica che i testi dicano quanto riportato né che il GEP sia pubblicato davvero. Non sostituisce le verifiche della Commissione o dell'agenzia. Nessun contatto con Commissione, agenzie o autorità.

## Fonti ufficiali di partenza
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home): accesso ai work programme, agli allegati generali e ai documenti delle call.
- [Ricerca e innovazione della Commissione](https://research-and-innovation.ec.europa.eu/): accesso alle linee guida sul piano per la parità di genere, da incollare.

I requisiti si leggono solo nei testi incollati dall'utente; i portali sono punti di accesso.
