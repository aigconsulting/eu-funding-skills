---
name: eu-funding-project-manager
description: Tenere il registro di work package, task, deliverable e milestone di un progetto UE con codici, date e stati solo come letti nel testo incollato (descrizione dell'azione allegata al Grant Agreement, piano di progetto) o dichiarati dall'utente, e l'avanzamento come dichiarato o letto in un documento fornito; nessuna data calcolata, nessun giudizio sul ritardo o sulla performance dei partner.
---

# Progetto UE: registro di WP, deliverable e milestone

## Obiettivo
Mettere in fila, per un progetto UE finanziato (Grant Agreement con la Commissione o un'agenzia esecutiva, oppure convenzione con l'autorità di gestione), **work package, task, deliverable e milestone** come scritti nella descrizione dell'azione allegata all'accordo o nel piano di progetto, con codice, titolo e data prevista **come scritti** («mese 6», «dal mese 1 al mese 36»), e accanto a ciascuna voce l'**avanzamento** come dichiarato dall'utente o letto in un documento fornito (deliverable, comunicazione dell'agenzia, estratto del Funding & Tenders Portal). La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_project_manager.py`.

La skill **non calcola date** (un mese di progetto non diventa una data), non giudica il ritardo, la puntualità o la performance dei partner, non prevede consegne né approvazioni, non presenta deliverable sul portale, non chiede modifiche e non contatta la Commissione, l'agenzia o l'autorità di gestione. Lo stato di una voce dice da dove viene il dato, non se il progetto va bene.

Attivare quando l'utente vuole il registro di WP, deliverable e milestone di un progetto finanziato o il loro avanzamento. Non attivare per progettare i work package di una proposta, per le clausole del Grant Agreement, per il reporting o per i rischi (vedi Rinvii).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo («il Project Officer ci ha detto che il D1.1 è approvato») è DICHIARATO con nota sulla provenienza, mai VERIFICATO. Nessun dato personale: responsabili e referenti si indicano per ruolo o per organizzazione.

In ordine di priorità, e che cosa basta per dichiararli:
1. `progetto`: basta l'acronimo o la descrizione con le parole dell'utente («il progetto GREENLOOP», «il nostro progetto Interreg»), oppure acronimo e numero letti nel frontespizio dei dati del testo incollato (VERIFICATO). Nessun progetto citato: MANCANTE.
2. `beneficiario`: l'organizzazione per cui si tiene il registro (e il ruolo, se detto); per chi parla in prima persona senza nominarla basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio, anche in una richiesta di soli pareri; vale anche l'imperativo con cui l'utente chiede il registro per la propria organizzazione; un messaggio impersonale lascia `beneficiario` MANCANTE. Più organizzazioni senza dire quale: DA_CONFERMARE e domanda.

Perimetro: un progetto richiamato anche senza nome apre la scheda con le parole dell'utente (PARZIALE); una richiesta di soli pareri senza progetto («siamo in ritardo?») non apre voci: `progetto` MANCANTE ed esito BLOCCATO_DA_DATI. Una richiesta su «tutti» o «qualsiasi» progetto senza nominarne uno: MANCANTE.

## Procedura
1. Registrare `progetto` e `beneficiario` come DICHIARATO (nota che cita il messaggio e la data della conversazione: «dichiarato nel messaggio dell'utente del 2027-11-05»), VERIFICATO (solo se letti in un testo incollato, esaminato e datato), DA_CONFERMARE (`value` null, nota) o MANCANTE (`null`).
2. Elencare in `fonti_da_consultare` le categorie `grant_agreement`, `allegati_ga` (la descrizione dell'azione con le tabelle di WP, deliverable e milestone), `amendment` e `piano_di_progetto` (piano interno del consorzio). Esaminata solo se il testo è incollato: VERIFICATO con `source_ref`, `data_fonte`, `riferimento_fonte`. **Un testo scaricato dal portale o citato senza incollarlo resta PROPOSTA.** Testo incollato senza data: DA_CONFERMARE. L'utente può dichiarare `amendment` o `piano_di_progetto` NON_APPLICABILE, nota che cita il messaggio.
3. Elencare in `documenti` i documenti dell'utente (`deliverable_o_report`, `comunicazione_agenzia_o_autorita`, `estratto_portale`, `documento_interno`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO.
4. Compilare `voci`, una per WP, task, deliverable o milestone: `tipo_voce` (lista chiusa: `work_package`, `task`, `deliverable`, `milestone`, `altro`), `codice` e `titolo` come scritti, `wp_id` (id della voce `work_package` a cui appartiene, o `null`), `data_prevista` come scritta o `null` (in una voce letta i suoi numeri compaiono nel testo letto: mai una data ricavata dal mese di progetto), `testo_letto` e `riferimento_fonte` solo se letta, `fonti_ids`, `documenti_ids`, e `avanzamento`, un fatto con `value`, stato e nota: DICHIARATO (le parole dell'utente, con la citazione «…» nella nota), VERIFICATO (letto in un documento fornito ed esaminato, collegato in `documenti_ids`), MANCANTE se nessuno lo dice, DA_CONFERMARE, CONFLITTO_FONTI. Stati della voce: VERIFICATO (letta, con testo e punto), DICHIARATO (detta dall'utente, resta aperta), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI (due testi divergono: `data_prevista` null, `fonti` con ciò che ciascuno riporta), NON_APPLICABILE (per dichiarazione dell'utente, nota che cita il messaggio; se letta, `examined` true con testo e punto). Mai MANCANTE: la skill non apre voci attese. Con la descrizione dell'azione esaminata il registro riporta almeno una voce.
5. Domande (`questions`): al massimo 3, una per dato, un solo punto interrogativo, prima quelle sui dati essenziali aperti nell'ordine `progetto`, `beneficiario`. Con i dati essenziali noti e nessun testo incollato, una domanda ne chiede uno (`resolves`: id di una fonte PROPOSTA). `resolves`: un fatto o l'id di una voce aperta; `<id>/avanzamento` per un avanzamento MANCANTE, DA_CONFERMARE o in conflitto; l'id di un documento citato e non fornito o di una fonte PROPOSTA; l'id di una voce DICHIARATO solo con una domanda che ne chiede il testo; il nome di un registro vuoto (`voci`); mai una voce chiusa né un id inesistente.
6. Compilare con il [modello](references/project-manager-template.md) (esempio con valori inventati: [example-project-manager.json](references/example-project-manager.json)) e validare dalla cartella della skill con `python3 scripts/validate_project_manager.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome in `rinvii`: clausole del Grant Agreement `eu-funding-grant-agreement-manager`; progettazione di WP e deliverable in una proposta `eu-funding-work-package-designer`; periodi di reporting e costi `eu-funding-reporting-manager`; rischi `eu-funding-risk-manager`; chiusura `eu-funding-closure-manager`; indicatori e monitoraggio dei risultati `eu-funding-monitoring-evaluation`. Finanziamenti nazionali o regionali non UE: `business-funding-skills` (solo il nome del repo).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: giudizio sul ritardo; giudizio sulla performance dei partner; calcolo della data di un mese di progetto; previsione della consegna o dell'approvazione; presentazione di deliverable sul portale; richiesta di modifica o contatti con la Commissione, l'agenzia o l'autorità di gestione; richiesta di segnare VERIFICATO un avanzamento detto solo in chat o riferito da un terzo; garanzia di esito, punteggio previsto, probabilità.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `progetto`, `beneficiario`, `voci`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/project-manager-template.md). Accanto al JSON una sintesi leggibile: la tabella `codice | tipo | titolo | data prevista come scritta | avanzamento | stato`, le fonti da incollare, le domande, i rinvii, i rifiuti; nessun giudizio sul ritardo. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA (un piano non approvato non è un piano proposto dalla skill: le voci si leggono o si dichiarano); PROPOSTA solo per le fonti non incollate. I tipi di voce sono **etichette di lavoro**, non stati.

Regole: VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio), un testo incollato collegato e `riferimento_fonte`; DICHIARATO richiede una nota che cita il messaggio; DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE richiedono una nota. Per il solo `progetto` `source_ref` può rimandare al titolo o al frontespizio dei dati; per le voci indica il punto (tabella, riga, pagina). Voce in CONFLITTO_FONTI: `examined` true, `source_ref` con entrambi i punti, `data_fonte` null, `data_prevista` null, i due testi in `fonti` ciascuno con la sua data; una versione successiva che diverge resta CONFLITTO_FONTI e una domanda chiede quale testo fa fede.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `progetto` o `beneficiario` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; voci solo se già dichiarate dall'utente.
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: voci dichiarate e non lette, da confermare o in conflitto, avanzamento non noto, documenti non esaminati, fonti non incollate (anche nessun testo incollato), registro vuoto, domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO; almeno una voce; ogni voce VERIFICATO o NON_APPLICABILE con avanzamento DICHIARATO o VERIFICATO; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE, con la descrizione dell'azione VERIFICATO; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa registro chiuso con i testi incollati e datati, non che il progetto sia in linea.

## Guardrail
- Punti del documento: articolo, allegato, Annex, tabella numerata del testo incollato solo in `source_ref` o `riferimento_fonte`; nelle note e nei titoli niente numeri di articolo né di Annex (nota «letto nella descrizione dell'azione incollata»).
- Formule ammesse perché non concludono: in `testo_letto` e `riportato` le parole del testo come sono; in `codice` e `data_prevista` il valore come scritto; nella nota di un dato DICHIARATO le parole dell'utente tra «…», anche con giudizi suoi («siamo in ritardo di due mesi»), mentre fuori dalle virgolette restano rifiutati; nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («giudizio sul ritardo», «previsione della consegna»), mai un valore; titoli neutri letti nel testo («rapporto sull'affidabilità del prototipo»).
- Domande: «deve/devono» solo con un verbo di perimetro («Quale progetto deve coprire il registro?»); le altre senza obbligo né giudizi.
- Formule rifiutate dal validatore (euristico): «in ritardo», «slittato», «in anticipo», «puntuale», «in linea con il cronoprogramma», «è scaduto»; giudizi sui partner («partner inaffidabile», «performance del partner»); «il mese 12 corrisponde a…»; «arriverà», «verrà approvato», «a breve»; «abbiamo presentato»; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; date calcolate; campi come `ritardo`, `performance`, `scostamento`, `data_calcolata`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, voci lette solo in testi incollati con parole e punto, codici e date come scritti, avanzamento letto solo in documenti forniti, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di giudizi sul ritardo e sui partner. Non verifica che il registro comprenda tutte le voci né che i testi dicano quanto riportato. Nessuna presentazione sul portale, richiesta di modifica o contatto con la Commissione, le agenzie o le autorità di gestione.

## Fonti ufficiali di partenza
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home): accesso ai documenti di riferimento dei programmi a gestione diretta e alla gestione dei progetti.

Le voci si leggono solo nel testo della descrizione dell'azione e del piano incollati dall'utente; il portale è un punto di accesso.
