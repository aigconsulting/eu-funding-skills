---
name: eu-funding-post-submission-tracker
description: Tenere il registro degli eventi dopo l'invio di una proposta a una call, un topic o un avviso UE (ricevuta, comunicazioni dell'ente, richieste di chiarimenti o integrazioni, esito comunicato, invito alla preparazione dell'accordo, risposte dell'organizzazione) e dei termini, solo come letti nei testi incollati o come dichiarati dall'utente, con date e termini come scritti; nessuna previsione di esito o di tempi, nessun termine calcolato, nessuna azione proposta o eseguita, nessun monitoraggio.
---

# Registro degli eventi dopo l'invio della proposta UE

## Obiettivo
Tenere, per una proposta presentata e per l'organizzazione dell'utente, il **registro degli eventi dopo l'invio**: ricevuta di presentazione, comunicazioni dell'ente, richieste di chiarimenti o integrazioni, esito comunicato, invito alla preparazione dell'accordo, risposte dell'organizzazione, con la **data come scritta**, e dei **termini come scritti** (anche relativi, «entro 10 giorni dal ricevimento»). Ogni evento è **letto** nei testi che l'utente incolla (ricevuta, comunicazioni, area del portale, call) oppure **dichiarato** dall'utente e in tal caso resta aperto finché non si legge. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_post_submission_tracker.py`.

La skill **non** prevede l'esito né i tempi («a breve», «dovrebbe arrivare»), **non** interpreta un silenzio, **non** calcola termini né li converte in date, **non** propone né esegue azioni (risposte, firme, caricamenti, ricorsi) e non dice di averle eseguite, **non** monitora: nessuna ricerca ricorrente, nessun promemoria, nessun controllo di caselle o portali. Il registro vale per i testi incollati in questa conversazione; un registro senza nuovi eventi non prova che non ce ne siano.

Attivare quando l'utente vuole mettere in fila ciò che è successo dopo l'invio della proposta, sui testi che ha ricevuto. Non attivare per controllare i file prima dell'invio o gestire l'accordo di sovvenzione firmato (vedi Rinvii).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo («il coordinatore dice che siamo in lista di riserva») è DICHIARATO con nota sulla provenienza, mai VERIFICATO; se il terzo riferisce una previsione, va in `refused` con il nome del tema e la provenienza, senza la previsione. Nessun dato personale: ruoli e organizzazioni, mai persone nominate; nessun numero di protocollo riservato né credenziali.

In ordine di priorità, e che cosa basta per dichiararli:
1. `proposta`: basta l'acronimo o il riferimento della proposta presentata con le parole dell'utente («la nostra proposta AQUA-EX»), oppure il riferimento letto nella ricevuta incollata (VERIFICATO). Nessuna proposta citata, o «tutte»: MANCANTE.
2. `organizzazione`: il soggetto che ha presentato o partecipa; «organizzazione dell'utente» DICHIARATO anche per una richiesta all'imperativo o senza soggetto («dimmi…», «tienimi…»); MANCANTE solo se il messaggio parla esplicitamente di terzi o se «tutti»/«qualsiasi» riguardano il soggetto (vedi «Tutti e qualsiasi»).

«Tutti» e «qualsiasi»: rendono MANCANTE solo il dato a cui la parola si riferisce. `organizzazione` è MANCANTE solo se la parola riguarda il soggetto («per qualsiasi organizzazione», «per tutti i nostri clienti»); se riguarda call, programmi, proposte o progetti («qualsiasi bando», «tutte le proposte») l'organizzazione resta DICHIARATO «organizzazione dell'utente».

Altro fatto, non bloccante ma necessario per chiudere la scheda: `opportunita` (la call o il topic, con le parole dell'utente o il titolo letto). Non indicata: MANCANTE, e la scheda resta PARZIALE.

Perimetro: una domanda di sola previsione senza proposta («quando esce l'esito?») non apre voci: `proposta` MANCANTE ed esito BLOCCATO_DA_DATI.

## Procedura
1. Registrare `proposta`, `organizzazione` e `opportunita` come DICHIARATO (nota che cita il messaggio e la data della conversazione), VERIFICATO (letti in un testo incollato, esaminato e datato), DA_CONFERMARE o MANCANTE.
2. Elencare in `fonti_da_consultare` le categorie `call_o_avviso` (pagina della call o del topic, avviso) e `pagina_o_area_del_portale` (area della proposta, messaggi del portale, schermata dello stato). Esaminata solo se il testo è incollato; **un testo citato senza incollarlo resta PROPOSTA**; testo senza data: DA_CONFERMARE, oppure la data di consultazione dichiarata dall'utente con nota «data di consultazione». L'utente può dichiarare NON_APPLICABILE una categoria, nota che cita il messaggio: la skill non lo deduce. Una fonte incollata senza data porta `riferimento_fonte` se se ne legge un punto.
3. Elencare in `documenti` i testi dell'utente (`ricevuta`, `comunicazione_ente`, `risposta_dell_organizzazione`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO. Un documento è fornito solo se il suo testo è nella conversazione: «ti inoltro», «te la giro», «ti allego» o «ce l'ho» senza il testo incollato lo citano soltanto, e una domanda ne chiede il testo.
4. Compilare `eventi`: `tipo_evento` (etichetta di lavoro, lista chiusa: `ricevuta_di_presentazione`, `comunicazione_dell_ente`, `richiesta_di_chiarimenti_o_integrazioni`, `esito_comunicato`, `invito_alla_preparazione_dell_accordo`, `risposta_dell_organizzazione`, `altro`), `descrizione` come scritta o detta, `data_come_scritta`, `testo_letto` e `riferimento_fonte` se letto, `fonti_ids`, `documenti_ids`. Stati: VERIFICATO (letto), DICHIARATO (detto dall'utente o riferito da un terzo: resta aperto), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE (per dichiarazione dell'utente). Mai MANCANTE né PROPOSTA: la skill non apre eventi attesi.
5. Compilare `termini`: `descrizione`, `termine_come_scritto` (come scritto o detto, anche relativo; mai convertito), `eventi_ids` (eventi a cui si riferisce), testo e punto se letto. Un termine letto è VERIFICATO; detto in chat è DICHIARATO e resta aperto.
6. Domande: al massimo 3, prima `proposta`, poi `organizzazione`. `resolves` come nella regola comune: dato aperto (anche `opportunita`), documento citato e non fornito, fonte PROPOSTA, registro vuoto (`eventi`), evento o termine DICHIARATO solo chiedendone il documento («Può incollare la comunicazione dell'ente del 15 gennaio?»); mai una voce chiusa da un testo letto.
7. Compilare con il [modello](references/post-submission-tracker-template.md) (esempio con valori inventati: [example-post-submission-tracker.json](references/example-post-submission-tracker.json)) e validare dalla cartella della skill con `python3 scripts/validate_post_submission_tracker.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md). Come si registrano eventi e termini: [evidence-protocol.md](references/evidence-protocol.md); punti di accesso: [official-sources.md](references/official-sources.md).

## Rinvii
Solo testo, con il nome in `rinvii`: ricerca e registro della call `eu-funding-call-finder`; controllo dei file prima dell'invio `eu-funding-submission-checker`; clausole dell'accordo di sovvenzione firmato `eu-funding-grant-agreement-manager`; parametri di budget `eu-funding-financial-checker`; requisiti di partecipazione `eu-funding-eligibility-checker`. Misure nazionali o regionali non cofinanziate dall'UE: `business-funding-skills` (solo il nome del repo).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: previsione dei tempi dell'esito; previsione dell'esito o probabilità di successo; interpretazione del silenzio dell'ente; termini calcolati o convertiti in date; risposta all'ente, firma, caricamento o ricorso; monitoraggio ricorrente o promemoria; richiesta di segnare VERIFICATO un evento detto solo in chat o riferito da un terzo.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `proposta`, `organizzazione`, `opportunita`, `eventi`, `termini`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/post-submission-tracker-template.md). Accanto al JSON una sintesi leggibile: gli eventi `data come scritta | tipo | descrizione | fonte e punto | stato`, i termini `termine come scritto | eventi | fonte e punto | stato`, i testi da incollare, le domande, i rinvii, i rifiuti; nessuna previsione né azione. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le fonti non incollate. I tipi di evento sono **etichette di lavoro**, non stati né tappe obbligate.

VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio), un testo incollato collegato e `riferimento_fonte`; DICHIARATO richiede una nota che cita il messaggio (con la citazione «…» se porta date o numeri); gli altri stati non noti richiedono una nota. Voce in CONFLITTO_FONTI (forma unica): restano compilati `tipo_evento` e `descrizione`; vanno a null i campi che divergono (`data_come_scritta`, `termine_come_scritto`); `examined` true, `testo_letto` null, `source_ref` (e `riferimento_fonte`, se compilato) con entrambi i punti, `data_fonte` null; i due testi in `fonti`, ciascuno con la sua data, e fra i documenti o le fonti della scheda, dove restano ciascuno VERIFICATO con la sua data; la skill non decide quale prevale e una domanda chiede quale testo fa fede. Voce NON_APPLICABILE (per dichiarazione dell'utente, mai dedotta): nota che cita il messaggio; se letta nel testo incollato restano `examined` true, `source_ref`, `data_fonte`, `testo_letto` e `riferimento_fonte`; vanno a null `data_come_scritta` o `termine_come_scritto`. Ancora sulla forma unica di CONFLITTO_FONTI: in una voce di registro `fonti_ids` (o `documenti_ids`) elenca entrambi i testi in conflitto; i campi di valore che non divergono restano nei loro campi e i loro numeri compaiono in `fonti[].riportato`, che riporta il passo letto in ciascun testo (non solo le parole che divergono).

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `proposta` o `organizzazione` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; eventi e termini solo se già dichiarati dall'utente o letti in un testo fornito.
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: opportunità non indicata, nessun evento letto o dichiarato, eventi o termini dichiarati e non letti, voci da confermare, non verificabili o in conflitto, documenti non esaminati, fonti non incollate (anche nessun testo incollato), domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO; ogni evento e termine VERIFICATO o NON_APPLICABILE; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa registro come letto nei testi incollati e datati: **non** che non ci siano altri eventi, né una previsione sull'esito o sui tempi.

## Guardrail
- Punti del documento (paragrafo della comunicazione, riga della ricevuta, riga di stato del portale) solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni una formula neutra («letto nella comunicazione incollata»).
- Formule ammesse perché non concludono: in `testo_letto` e `riportato` le parole del testo come sono (anche «invited to grant agreement preparation»); `descrizione`, `data_come_scritta` e `termine_come_scritto` come scritti o detti; nella nota di un dato DICHIARATO le parole dell'utente tra «…», anche con le sue attese; nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («previsione dei tempi dell'esito»), mai un valore.
- Domande: «deve/devono» solo con un verbo di perimetro («Quale proposta deve tenere il registro?») (tenere, essere tenuto, coprire, riguardare, riferirsi, includere, preparare, elencare, contenere, esaminare, descrivere, trattare, registrare); le altre senza obbligo, importi né giudizi.
- Formule rifiutate dal validatore (euristico) fuori dalle parole lette e dalle citazioni dell'utente: «l'esito arriverà a breve», «la convenzione dovrebbe arrivare»; «la proposta sarà finanziata», «esito positivo atteso»; «abbiamo inviato la risposta»; «nessuna novità esiste», «il silenzio equivale a…»; «ti avviserò», «monitorerò»; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; campi come `azioni_proposte`, `promemoria`, `monitoraggio`, `prossimi_passi`, `previsione_esito`, `scadenza_calcolata`; nomi di persone con titolo, email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, eventi e termini letti solo in testi incollati con parole e punto, date e termini con numeri solo come scritti o detti, collegamenti fra termini ed eventi esistenti, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di previsioni, azioni e monitoraggio. Non verifica che il registro sia completo, che il mittente di una comunicazione sia autentico né che i testi dicano quanto riportato.

## Fonti ufficiali di partenza
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/): area della proposta e messaggi, da incollare.
- Siti delle autorità di gestione per gli avvisi in gestione concorrente, indicati dall'utente o letti nel testo incollato.

Eventi e termini si leggono solo nei testi incollati dall'utente o si registrano come dichiarati; i portali sono punti di accesso (vedi [official-sources.md](references/official-sources.md)).
