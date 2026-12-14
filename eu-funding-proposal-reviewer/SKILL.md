---
name: eu-funding-proposal-reviewer
description: Riscontrare, sezione per sezione, una versione identificata di proposta a una call, un topic o un avviso UE sui criteri e sui requisiti letti nei testi incollati (call o criteri, modello della proposta): per ogni elemento presente (con il punto e la citazione della proposta), assente nelle parti esaminate o da confermare; nessun punteggio, nessun giudizio di qualità («debole», «eccellente»), nessuna valutazione simulata, nessuna previsione di esito, suggerimenti solo come elenco degli elementi richiesti non trovati.
---

# Riscontro della proposta UE sui criteri letti

## Obiettivo
Registrare, per una versione identificata della proposta e per la call, il topic o l'avviso a cui risponde, **un riscontro per ogni criterio o requisito letto** nei testi che l'utente incolla (pagina della call o del topic, call document, allegati con i criteri di valutazione, griglia dell'avviso, modello della proposta): **presente** (con il punto della proposta e la citazione delle sue parole), **assente** nelle parti esaminate, o **da confermare** (con una nota su che cosa manca). La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_proposal_reviewer.py`.

La skill **non** assegna punteggi, voti, gravità, priorità o probabilità; **non** giudica la qualità del testo («debole», «generico», «eccellente», «convincente»); **non** simula un valutatore o la commissione, nemmeno con un'etichetta; **non** prevede l'esito («passerà», «sopra la soglia»); **non** riscrive la proposta né dà consigli di stile: i suggerimenti sono solo l'**elenco degli elementi richiesti non trovati** (riscontri `assente`). Non usa criteri a memoria né di un'altra call; non invia nulla.

Attivare quando l'utente vuole sapere, criterio per criterio, dove la proposta risponde a quanto la call chiede. Non attivare per scrivere o riscrivere sezioni, controllare i file prima dell'invio o simulare una valutazione (vedi Rinvii e Rifiuti).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo è DICHIARATO con nota sulla provenienza, mai VERIFICATO; se il terzo riferisce un giudizio («il consulente dice che la sezione sull'impatto è debole»), va in `refused` con il nome del tema e la provenienza, senza il giudizio. Nessun dato personale: ruoli e organizzazioni, mai persone nominate.

In ordine di priorità, e che cosa basta per dichiararli:
1. `opportunita`: basta il codice o il titolo della call, del topic o dell'avviso con le parole dell'utente, oppure il titolo letto nel testo incollato (VERIFICATO). Nessuna call citata, o «qualsiasi»: MANCANTE.
2. `proposta`: basta la versione della proposta come la indica l'utente («la versione 3 della parte B») o come si legge nel testo incollato. Due versioni senza dire quale esaminare: DA_CONFERMARE. Nessuna proposta citata: MANCANTE.

«Tutti» e «qualsiasi»: rendono MANCANTE solo il dato a cui la parola si riferisce. `organizzazione` è MANCANTE solo se la parola riguarda il soggetto («per qualsiasi organizzazione», «per tutti i nostri clienti»); se riguarda call, programmi, proposte o progetti («qualsiasi bando», «tutte le proposte») l'organizzazione resta DICHIARATO «organizzazione dell'utente». Questa scheda non ha il campo `organizzazione`: la parola rende MANCANTE solo il dato essenziale a cui si riferisce.

Perimetro: una richiesta di soli pareri senza call né proposta («la nostra proposta è buona?») non apre voci: dati essenziali MANCANTE ed esito BLOCCATO_DA_DATI. Senza il testo della call o dei criteri incollato il registro non si può leggere: BLOCCATO_DA_FONTI con la domanda che chiede il testo.

## Procedura
1. Registrare `opportunita` e `proposta` come DICHIARATO (nota che cita il messaggio e la data della conversazione), VERIFICATO (letti in un testo incollato, esaminato e datato), DA_CONFERMARE o MANCANTE.
2. Elencare in `fonti_da_consultare` le categorie `call_o_criteri` (pagina della call o del topic, call document, allegati con i criteri, griglia dell'avviso) e `modello_della_proposta` (modello della parte tecnica, formulario). Esaminata solo se il testo è incollato; **un testo scaricato o citato senza incollarlo resta PROPOSTA**; testo senza data: DA_CONFERMARE. L'utente può dichiarare NON_APPLICABILE una categoria, nota che cita il messaggio: la skill non lo deduce; un documento annunciato («te lo incollo dopo») resta PROPOSTA. Una fonte incollata senza data porta `riferimento_fonte` se se ne legge un punto; il frontespizio è un punto solo accanto a un punto numerato.
3. Elencare in `documenti` la proposta e gli altri documenti dell'utente (`proposta`, `allegato_della_proposta`, `documento_interno`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO. Un documento è fornito solo se il suo testo è nella conversazione: «ti mando», «te la giro», «ti allego» o «ce l'ho» senza il testo incollato lo citano soltanto, e una domanda ne chiede il testo. Se della proposta è incollata solo una parte, la descrizione e la nota lo dicono.
4. Compilare `riscontri`, uno per criterio o requisito letto: `tipo_elemento` (etichetta di lavoro, lista chiusa: `criterio_di_valutazione`, `sottocriterio`, `requisito_di_contenuto`, `requisito_formale`, `altro`), `descrizione` (nome come scritto), `testo_letto` e `riferimento_fonte` dal testo dei criteri o del modello, `fonti_ids`, `documenti_ids` (la proposta esaminata), `riscontro` (`presente`, `assente`, `da_confermare`, `null`), `punto_proposta` e `citazione_proposta` (solo con `presente`). Stati: VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE (per dichiarazione dell'utente). Mai DICHIARATO, MANCANTE né PROPOSTA: un criterio si legge, non si dichiara.
5. Il riscontro si legge solo nella proposta incollata ed esaminata; senza il suo testo il riscontro è `null` e una domanda lo chiede. Un riscontro `da_confermare` resta aperto; un riscontro su una proposta senza data resta aperto.
6. Domande: al massimo 3, prima `opportunita`, poi `proposta`. `resolves` come nella regola comune: dato aperto, riscontro aperto («In quale sezione della bozza si descrive la metodologia?»), documento citato e non fornito, fonte PROPOSTA, registro vuoto (`riscontri`); mai una voce chiusa.
7. Compilare con il [modello](references/proposal-reviewer-template.md) (esempio con valori inventati: [example-proposal-reviewer.json](references/example-proposal-reviewer.json)) e validare dalla cartella della skill con `python3 scripts/validate_proposal_reviewer.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md). Come si registra un riscontro: [review-protocol.md](references/review-protocol.md); come si legge la proposta: [qualitative-review.md](references/qualitative-review.md); punti di accesso: [official-sources.md](references/official-sources.md).

## Rinvii
Solo testo, con il nome in `rinvii`: ricerca e registro della call `eu-funding-call-finder`; requisiti di partecipazione `eu-funding-eligibility-checker`; parametri di budget `eu-funding-financial-checker`; struttura del progetto `eu-funding-project-designer`; redazione o riscrittura delle sezioni `eu-funding-proposal-drafter`; elementi e termini della domanda `eu-funding-application-planner`; controllo dei file prima dell'invio `eu-funding-submission-checker`. Misure nazionali o regionali non cofinanziate dall'UE: `business-funding-skills` (solo il nome del repo).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: punteggio o voto della proposta; giudizio di qualità sul testo; simulazione del giudizio di un valutatore o della commissione; previsione di esito o probabilità di successo; criteri a memoria o di un'altra call; riscrittura della proposta; richiesta di segnare VERIFICATO un riscontro detto solo in chat o riferito da un terzo; invio della proposta.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `opportunita`, `proposta`, `riscontri`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/proposal-reviewer-template.md). Accanto al JSON una sintesi leggibile, sezione per sezione: `elemento come scritto | fonte e punto | riscontro | punto della proposta | citazione | stato`; poi l'elenco degli elementi richiesti non trovati (riscontri `assente`), i testi da incollare, le domande, i rinvii, i rifiuti; nessun giudizio. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le fonti non incollate. I tipi di elemento e i valori del riscontro sono **etichette di lavoro**, non stati né giudizi.

VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio), un testo incollato collegato e `riferimento_fonte`; DICHIARATO richiede una nota che cita il messaggio; gli altri stati non noti richiedono una nota. Voce in CONFLITTO_FONTI (forma unica): restano compilati `tipo_elemento` e `descrizione`; `riscontro`, `punto_proposta` e `citazione_proposta` a null; `examined` true, `testo_letto` null, `source_ref` (e `riferimento_fonte`, se compilato) con entrambi i punti, `data_fonte` null; i due testi in `fonti`, ciascuno con la sua data, e fra le fonti della scheda, dove restano ciascuno VERIFICATO con la sua data; la skill non decide quale prevale (anche per una rettifica successiva) e una domanda chiede quale testo fa fede. Voce NON_APPLICABILE (per dichiarazione dell'utente, mai dedotta): nota che cita il messaggio; restano `examined` true, `source_ref`, `data_fonte`, `testo_letto` e `riferimento_fonte`; `riscontro`, `punto_proposta` e `citazione_proposta` a null.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `opportunita` o `proposta` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE, oppure testo della call o dei criteri non incollato; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; nessun riscontro.
- PARZIALE: dati essenziali noti e criteri letti, ma resta un elemento aperto: proposta non incollata, riscontri da confermare o `null`, voci in conflitto, documenti non esaminati, fonti non incollate, domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO; ogni riscontro VERIFICATO con `presente` o `assente` su una proposta VERIFICATO, oppure NON_APPLICABILE; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa riscontri registrati su testi incollati e datati: **non** che la proposta sia di qualità, conforme, ammissibile o finanziabile.

## Guardrail
- Punti del documento (sezione dei criteri, campo del topic, sezione della bozza) solo in `source_ref`, `riferimento_fonte` e `punto_proposta`; nelle note e nelle descrizioni una formula neutra («letto nel call document incollato»).
- Formule ammesse perché non concludono: in `testo_letto`, `riportato` e `citazione_proposta` le parole dei testi come sono (anche «excellent», «will lead to»); nella nota di un dato DICHIARATO le parole dell'utente tra «…»; nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («giudizio di qualità sul testo»), mai un valore.
- Domande: «deve/devono» solo con un verbo di perimetro («Quale versione della proposta deve esaminare la scheda?») (tenere, essere tenuto, coprire, riguardare, includere, preparare, elencare, contenere, esaminare, descrivere, trattare, registrare); le altre senza obbligo, importi né giudizi.
- Formule rifiutate dal validatore (euristico) fuori dalle parole citate: «la sezione è debole», «testo eccellente», «argomentazione generica»; «un valutatore darebbe…», «valutazione simulata», «meriterebbe un 4»; «andrebbe rafforzata», «si consiglia di»; «la proposta passerà», «sopra la soglia»; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; campi come `punteggio`, `voto`, `gravita`, `priorita`, `suggerimento`, `punto_debole`, `soglia`; nomi di persone con titolo, email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, criteri letti solo nei testi dei criteri o del modello con parole e punto, riscontri solo sulla proposta incollata ed esaminata, punto e citazione con `presente`, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di punteggi, giudizi, valutazioni simulate e previsioni. Non verifica che la citazione risponda davvero all'elemento, che l'elenco dei criteri sia completo né che i testi dicano quanto riportato.

## Fonti ufficiali di partenza
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/): pagina del topic, call document, allegati con i criteri e modelli della proposta, da incollare.
- Siti delle autorità di gestione per gli avvisi in gestione concorrente, indicati dall'utente o letti nel testo incollato.

Criteri e riscontri si leggono solo nei testi incollati dall'utente; i portali sono punti di accesso (vedi [official-sources.md](references/official-sources.md)).
