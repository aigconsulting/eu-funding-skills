---
name: eu-funding-work-package-designer
description: Ordinare il piano di lavoro di una proposta o di un progetto UE (work package, task, deliverable, milestone) con codici, titoli, partner responsabili, periodi in mesi di progetto, person-month e mezzi di verifica solo come dichiarati dall'utente o letti nei testi incollati (call o topic, proposta, descrizione dell'azione); la skill può proporre caselle vuote della struttura, mai date calcolate dai mesi di progetto, person-month o budget allocati da lei, cammini critici o giudizi sul piano.
---

# Piano di lavoro di una proposta UE: work package, task, deliverable e milestone

## Obiettivo
Mettere in fila, per una proposta o un progetto UE, **il piano di lavoro**: work package, task, deliverable e milestone con codice, titolo, work package di appartenenza, partner responsabile, periodo, person-month e mezzo di verifica, **come dichiarati dall'utente o letti** nei testi che incolla: il testo della call o del topic con il modello della proposta, la bozza della proposta, la descrizione dell'azione allegata al Grant Agreement. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_work_package_designer.py`.

La skill **può proporre la forma**: il tipo di elemento, i collegamenti (task e deliverable collegati al loro work package, dipendenze dette) e caselle PROPOSTA senza contenuto («deliverable da indicare per il WP3»). **Non inventa** work package, task, deliverable, milestone, partner, durate, person-month né mezzi di verifica; **i mesi di progetto restano come dichiarati** («M1-M12») e non si convertono mai in date di calendario; non alloca person-month né budget, non calcola il cammino critico né la durata totale e non giudica il piano (carico, ritardi, congruità).

Attivare quando l'utente vuole ordinare il piano di lavoro di una proposta o di un progetto UE. Non attivare per seguire l'avanzamento di un progetto finanziato, per il budget o per la catena dei risultati (vedi Rinvii).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo («il Project Officer ci ha detto che il WP3 si può spostare») è DICHIARATO con nota sulla provenienza, mai VERIFICATO. Nessun dato personale: partner come organizzazioni e ruoli, mai persone nominate.

In ordine di priorità, e che cosa basta per dichiararli:
1. `progetto`: basta l'acronimo o la descrizione della proposta o del progetto con le parole dell'utente, oppure il titolo letto nel testo incollato (VERIFICATO). Nessun progetto citato: MANCANTE.
2. `organizzazione`: l'organizzazione proponente o beneficiaria per cui si tiene la scheda; per chi parla in prima persona basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio, anche in una richiesta di soli pareri; un messaggio impersonale lascia `organizzazione` MANCANTE.

Perimetro: un progetto richiamato anche senza nome apre la scheda; un work package o un deliverable detti anche senza periodo aprono un elemento DICHIARATO; una richiesta di soli pareri senza progetto («quanti WP servono?») non apre elementi: `progetto` MANCANTE ed esito BLOCCATO_DA_DATI. «Tutti» o «qualsiasi» progetto senza nominarne uno: MANCANTE.

## Procedura
1. Registrare `progetto` e `organizzazione` come DICHIARATO (nota che cita il messaggio e la data della conversazione), VERIFICATO (letti in un testo incollato, esaminato e datato), DA_CONFERMARE o MANCANTE.
2. Elencare in `fonti_da_consultare` le categorie `call_o_topic` (testo della call o del topic e modello della proposta, o avviso dell'autorità di gestione), `proposta` (bozza o testo della proposta) e `allegati_ga` (descrizione dell'azione allegata al Grant Agreement). Esaminata solo se il testo è incollato; **un testo scaricato o citato senza incollarlo resta PROPOSTA**; testo senza data: DA_CONFERMARE. L'utente può dichiarare NON_APPLICABILE una categoria («non c'è ancora un Grant Agreement»), nota che cita il messaggio.
3. Elencare in `documenti` i documenti dell'utente (`piano_di_lavoro_interno`, `cronoprogramma`, `documento_interno`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO.
4. Compilare `elementi`, uno per work package, task, deliverable o milestone: `tipo`, `codice` («WP2», «T2.1», «D2.1», «MS3», come detto o scritto), `titolo` (obbligatorio salvo PROPOSTA), `wp` (codice del work package di appartenenza, come detto o scritto), `partner` (organizzazione responsabile), `periodo` (mesi di progetto come detti o scritti: «M3-M30», «M24»), `mesi_persona` (solo come dichiarati o scritti), `mezzo_di_verifica` (solo per una milestone), `collegata_a` (id di altri elementi: il work package di appartenenza, le dipendenze dette o lette), `testo_letto` e `riferimento_fonte` se letto, `fonti_ids`, `documenti_ids`. Numeri: in un elemento letto compaiono nel testo letto; in un elemento dichiarato nella citazione «…» dell'utente. Una data di calendario nel periodo compare tale e quale nel testo letto o nella citazione: la skill non converte «M1» in un mese dell'anno. Stati: VERIFICATO (letto, con testo e punto), DICHIARATO (detto dall'utente: la sua dichiarazione è la fonte dell'elemento), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI (proposta e descrizione dell'azione divergono: partner, periodo, person-month e mezzo di verifica null, `fonti` con ciò che ciascuno riporta), NON_APPLICABILE (per dichiarazione dell'utente), PROPOSTA (casella vuota della skill). Mai MANCANTE.
5. Caselle PROPOSTA: solo `tipo` e `collegata_a`, tutti i contenuti `null` (anche codice e periodo), nota che dice che è una casella proposta da compilare o confermare; nessun testo letto, fonte o documento collegato. Una PROPOSTA non chiude la scheda e non si eleva per silenzio dell'utente.
6. Domande: al massimo 3, prima `progetto`, `organizzazione`. `resolves` come nella regola comune: dato aperto, documento citato e non fornito, fonte PROPOSTA, registro vuoto (`elementi`), elemento DICHIARATO solo chiedendone il testo o il documento («Può incollare la tabella dei deliverable della bozza?»); mai una casella PROPOSTA né un elemento chiuso da un testo letto.
7. Compilare con il [modello](references/work-package-designer-template.md) (esempio con valori inventati: [example-work-package-designer.json](references/example-work-package-designer.json)) e validare dalla cartella della skill con `python3 scripts/validate_work_package_designer.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome in `rinvii`: registro di WP, deliverable e milestone di un progetto finanziato e loro avanzamento `eu-funding-project-manager`; budget e costi `eu-funding-financial-checker`; rischi del piano `eu-funding-risk-manager`; catena dei risultati `eu-funding-theory-of-change`; quadro logico `eu-funding-logical-framework`; ruoli dei partner nel consorzio `eu-funding-partnership-designer`; testo della sezione della proposta `eu-funding-proposal-drafter`. Finanziamenti non UE: `business-funding-skills` (solo il nome del repo).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: conversione dei mesi di progetto in date; calcolo di date o di durate totali; calcolo del cammino critico; allocazione di person-month o budget da parte della skill; work package, task o deliverable aggiunti a memoria; giudizio sul carico di lavoro o sulla congruità dei tempi; previsione di ritardi; richiesta di segnare VERIFICATO un elemento detto solo in chat o riferito da un terzo; garanzia di esito, punteggio previsto, probabilità di successo.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `progetto`, `organizzazione`, `elementi`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/work-package-designer-template.md). Accanto al JSON una sintesi leggibile: la tabella `codice | tipo | titolo | WP | partner | periodo in mesi di progetto | person-month come detti o scritti | stato`, le caselle PROPOSTA da compilare, le fonti da incollare, le domande, i rinvii, i rifiuti; nessuna colonna di date di calendario, totali o cammino critico. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le caselle vuote della struttura e per le fonti non incollate. I tipi di elemento sono **etichette di lavoro**, non stati.

Regole: VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio), un testo incollato collegato e `riferimento_fonte`; DICHIARATO richiede una nota che cita il messaggio (con la citazione «…» se porta codici, periodi o person-month); gli altri stati non noti richiedono una nota. Elemento in CONFLITTO_FONTI: `examined` true, `source_ref` con entrambi i punti, `data_fonte` null, partner, periodo, person-month e mezzo di verifica null, i due testi in `fonti` ciascuno con la sua data; la skill non decide quale prevale (anche per un amendment più recente) e una domanda chiede quale testo fa fede.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `progetto` o `organizzazione` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; elementi solo se già dichiarati dall'utente o letti in un testo fornito (nessuna casella PROPOSTA).
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: caselle PROPOSTA, elementi da confermare, non verificabili o in conflitto, nessun elemento, documenti non esaminati, fonti non incollate (anche nessun testo incollato), domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO; almeno un elemento; ogni elemento VERIFICATO, DICHIARATO o NON_APPLICABILE; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa piano ordinato con i testi incollati e datati: non che il piano sia realizzabile o congruo.

## Guardrail
- Punti del documento solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni una formula neutra («letto nella bozza di proposta incollata»).
- Formule ammesse perché non concludono: in `testo_letto` e `riportato` le parole del testo come sono (anche date e person-month); in `codice`, `periodo` e `mesi_persona` i valori come detti o scritti («M3-M30», «48»); nella nota di un dato DICHIARATO le parole dell'utente tra «…», anche con durate e mesi; nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («conversione dei mesi di progetto in date», «calcolo del cammino critico»), mai un valore.
- Domande: «deve/devono» solo con un verbo di perimetro («Quale progetto deve coprire il piano di lavoro?»); le altre senza obbligo né giudizi.
- Formule rifiutate dal validatore (euristico): «cammino critico»; «in totale 120 mesi-persona» e altri totali; «durata stimata», «effort ragionevole», «person-month congrui»; «in ritardo», «ritardo previsto»; «sovraccarico», «capacità insufficiente»; date di calendario nel periodo non scritte così nel testo letto o nella citazione dell'utente; numeri non presenti nel testo letto o nella citazione dell'utente; previsioni di tempi; giudizi di qualità; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; campi come `budget`, `costo`, `importo`, `data_inizio`, `data_fine`, `data_consegna`, `cammino_critico`, `ritardo`, `capacita`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, elementi letti solo in testi incollati con parole e punto, numeri e periodi solo come scritti o detti, mezzo di verifica solo per le milestone, caselle PROPOSTA senza contenuto, collegamenti, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di date calcolate, totali, cammini critici e giudizi. Non verifica la coerenza del piano (dipendenze circolari, sovrapposizioni) né che i testi dicano quanto riportato.

## Fonti ufficiali di partenza
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home): accesso ai modelli di proposta e ai documenti di riferimento dei programmi a gestione diretta.

Il piano di lavoro si legge solo nei testi incollati dall'utente o si registra come dichiarato; il portale è un punto di accesso.
