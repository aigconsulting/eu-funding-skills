---
name: eu-funding-closure-manager
description: Tenere il registro degli obblighi di chiusura, del saldo e dopo la chiusura di un progetto UE (relazione finale, pagamento del saldo, conservazione dei documenti, controlli e audit, sfruttamento e diffusione dei risultati, restituzioni) letti solo nel testo incollato del Grant Agreement e dei suoi allegati o dichiarati dall'utente, con il periodo come scritto e l'evento di chiusura come dichiarato o letto; nessun importo del saldo calcolato, nessuna data di conservazione calcolata, nessuna chiusura dichiarata dalla skill.
---

# Chiusura UE: registro degli obblighi di chiusura e dopo la chiusura

## Obiettivo
Mettere in fila, per un progetto UE che si avvicina alla fine o è finito, **gli obblighi di chiusura e quelli che sopravvivono al progetto** come scritti nel Grant Agreement e nei suoi allegati (o nella convenzione con l'autorità di gestione): relazione finale, pagamento del saldo, conservazione dei documenti, controlli e audit, sfruttamento e diffusione dei risultati, comunicazione, restituzioni o recuperi. Ogni obbligo porta le parole del testo, il punto e il periodo **come scritto** («per 5 anni dopo il pagamento del saldo»). L'evento di chiusura (fine delle attività, relazione finale presentata, saldo pagato, lettera di chiusura) si registra come dichiarato o letto in una comunicazione fornita. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_closure_manager.py`.

La skill **non calcola** l'importo del saldo né la data in cui un obbligo finisce, non stima il rischio di recupero, non dichiara chiuso il progetto (la chiusura si legge in una comunicazione o si dichiara), non prevede pagamenti, non elimina documenti, non presenta la relazione finale e non contatta la Commissione, l'agenzia o l'autorità di gestione.

Attivare quando l'utente vuole sapere che cosa resta da fare alla chiusura e dopo. Non attivare per le clausole del Grant Agreement in generale, per il reporting dei periodi intermedi o per la preparazione a un audit (vedi Rinvii).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo («il Project Officer dice che il saldo è stato pagato») è DICHIARATO con nota sulla provenienza, mai VERIFICATO. Nessun dato personale.

In ordine di priorità, e che cosa basta per dichiararli:
1. `progetto`: basta l'acronimo o la descrizione con le parole dell'utente, oppure acronimo e numero letti nel frontespizio dei dati del testo incollato (VERIFICATO). Nessun progetto citato: MANCANTE.
2. `beneficiario`: l'organizzazione per cui si tiene il registro; per chi parla in prima persona senza nominarla basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio, anche in una richiesta di soli pareri; vale lo stesso per una richiesta rivolta alla skill, anche all'imperativo o senza soggetto (vedi «Soggetto della richiesta»); `beneficiario` resta MANCANTE solo se il messaggio parla esplicitamente di terzi o di «tutti»/«qualsiasi».

Dato non essenziale: `evento_di_chiusura`, come dichiarato («abbiamo presentato la relazione finale») o letto in una comunicazione fornita (VERIFICATO); «abbiamo finito le attività» è la fine delle attività, non il saldo né la chiusura; nessun evento detto: MANCANTE (la scheda non è COMPLETO).

Soggetto della richiesta: una richiesta rivolta alla skill, anche all'imperativo («fammi…», «dimmi…», «calcolami…», «controllami…») o senza soggetto espresso, vale come richiesta dell'utente per la propria organizzazione: quando la scheda registra il soggetto (`organizzazione` o `beneficiario`), è «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio. Resta MANCANTE solo se il messaggio parla esplicitamente di terzi («per un nostro cliente», «di un'altra organizzazione») o di «tutti»/«qualsiasi» («fammi il registro di tutti i progetti europei»).

Perimetro: il progetto si apre con la voce minima (DICHIARATO con le parole dell'utente, anche senza nome; esito al più PARZIALE) quando il messaggio porta un contenuto sul progetto: un fatto, un testo incollato, una call o un programma nominati («il nostro progetto LIFE»), una componente descritta («la nostra piattaforma per gli agricoltori»); parole generiche che indicano solo il progetto («il nostro progetto», «la nostra idea», «la nostra soluzione») non sono un contenuto; una domanda di soli pareri senza alcun contenuto («rischiamo un recupero?») non apre voci: `progetto` MANCANTE ed esito BLOCCATO_DA_DATI. «Tutti» o «qualsiasi» progetto senza nominarne uno: MANCANTE.

## Procedura
1. Registrare `progetto`, `beneficiario` ed `evento_di_chiusura` come DICHIARATO (nota che cita il messaggio e la data della conversazione), VERIFICATO (letti in un testo o documento fornito, esaminato e datato), DA_CONFERMARE o MANCANTE.
2. Elencare in `fonti_da_consultare` le categorie `grant_agreement`, `allegati_ga` e `amendment`. Esaminata solo se il testo è incollato; **un testo scaricato o citato senza incollarlo resta PROPOSTA**; testo senza data: DA_CONFERMARE. L'utente può dichiarare `amendment` NON_APPLICABILE, nota che cita il messaggio.
3. Elencare in `documenti` i documenti dell'utente (`rapporto_finale`, `comunicazione_agenzia_o_autorita`, `estratto_portale`, `documento_interno`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO.
4. Compilare `obblighi`, uno per obbligo: `tipo_obbligo` (lista chiusa: `rapporto_finale`, `pagamento_del_saldo`, `conservazione_documenti`, `controlli_e_audit`, `sfruttamento_e_diffusione`, `comunicazione_e_visibilita`, `restituzione_o_recupero`, `altro`), `descrizione` neutra, `testo_letto` e `riferimento_fonte` se letto, `periodo` **solo come letto** (in un obbligo dichiarato è `null`: si chiede con il testo; i suoi numeri compaiono nel testo letto; mai convertito in una data di fine), `fonti_ids`, `documenti_ids`. Stati: VERIFICATO, DICHIARATO (resta aperto), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI (`periodo` null se è il valore che diverge, `fonti` con ciò che ciascun testo riporta), NON_APPLICABILE (per dichiarazione dell'utente, nota che cita il messaggio; se letto, `examined` true con testo e punto e `periodo` null). Mai MANCANTE. Con un testo esaminato il registro riporta almeno un obbligo.
5. Domande: al massimo 3, prima `progetto`, `beneficiario`. Con i dati essenziali noti e nessun testo incollato, una domanda ne chiede uno (`resolves`: id di una fonte PROPOSTA). `resolves` come nella regola comune: dato aperto (anche `evento_di_chiusura`), documento citato e non fornito, fonte PROPOSTA, registro vuoto (`obblighi`), voce DICHIARATO solo chiedendone il testo.
6. Compilare con il [modello](references/closure-manager-template.md) (esempio con valori inventati: [example-closure-manager.json](references/example-closure-manager.json)) e validare dalla cartella della skill con `python3 scripts/validate_closure_manager.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome in `rinvii`: clausole del Grant Agreement `eu-funding-grant-agreement-manager`; relazioni e costi dei periodi `eu-funding-reporting-manager`; deliverable e milestone ancora aperti `eu-funding-project-manager`; evidenze per un audit `eu-funding-audit-readiness`; sfruttamento dei risultati e proprietà intellettuale `eu-funding-ipr-manager`; piano di diffusione `eu-funding-dissemination-planner`. Finanziamenti nazionali o regionali non UE: `business-funding-skills` (solo il nome del repo).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: calcolo dell'importo del saldo; calcolo della data di fine di un obbligo; stima del rischio di recupero; dichiarazione di chiusura del progetto; previsione del pagamento; eliminazione di documenti; presentazione della relazione finale o contatti con la Commissione, l'agenzia o l'autorità di gestione; richiesta di segnare VERIFICATO un evento detto solo in chat o riferito da un terzo; garanzia di esito, punteggio previsto, probabilità.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `progetto`, `beneficiario`, `evento_di_chiusura`, `obblighi`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/closure-manager-template.md). Accanto al JSON una sintesi leggibile: l'evento di chiusura come dichiarato o letto e la tabella `obbligo | tipo | punto del testo | periodo come scritto | stato`, le fonti da incollare, le domande, i rinvii, i rifiuti; nessuna data di fine, nessun importo del saldo. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le fonti non incollate. Gli esiti sono solo quelli qui sotto: la skill non ha esiti propri di «chiusura documentata» o «chiusura parziale». I tipi di obbligo sono **etichette di lavoro**, non stati.

Regole: VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio), un testo incollato collegato e `riferimento_fonte`; DICHIARATO richiede una nota che cita il messaggio; gli altri stati non noti richiedono una nota. Voce in CONFLITTO_FONTI (forma unica): restano compilati i campi che identificano la voce (nome, descrizione, titolo, codice, tipo); vanno a null solo i campi di valore che divergono fra i due testi; `examined` true, `testo_letto` null, `source_ref` (e `riferimento_fonte`, se compilato) con entrambi i punti, `data_fonte` null; i due testi in `fonti`, ciascuno con la sua data, e fra le fonti o i documenti della scheda, dove restano ciascuno VERIFICATO con la sua data (anche due testi della stessa categoria: bando e rettifica, topic e corrigendum); un amendment che diverge resta CONFLITTO_FONTI e una domanda chiede quale testo fa fede.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `progetto` o `beneficiario` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; obblighi solo se già dichiarati dall'utente.
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: evento di chiusura non noto, obblighi dichiarati e non letti, da confermare o in conflitto, nessun obbligo, documenti non esaminati, fonti non incollate (anche nessun testo incollato), domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO (anche l'evento di chiusura); almeno un obbligo; ogni obbligo VERIFICATO o NON_APPLICABILE; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE, con il Grant Agreement VERIFICATO; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa registro chiuso con i testi incollati e datati: non che il progetto sia chiuso né che gli obblighi siano assolti.

## Guardrail
- Punti del documento solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni una formula neutra («letto nel Grant Agreement incollato»).
- Formule ammesse perché non concludono: in `testo_letto` e `riportato` le parole del testo come sono; nel `periodo` il periodo come scritto; nella nota di un dato DICHIARATO le parole dell'utente tra «…», anche con durate e importi; nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («stima del rischio di recupero», «calcolo dell'importo del saldo»), mai un valore («rischio basso»).
- Domande: «deve/devono» solo con un verbo di perimetro («Quale progetto deve coprire il registro di chiusura?»); le altre senza obbligo, importi né giudizi.
- Formule rifiutate dal validatore (euristico): «il progetto è chiuso», «chiusura documentata», «saldo previsto», «riceverete il saldo», «verrà pagato», «a breve», «rischio di recupero», «rischio basso», «la conservazione cessa il…», «fino al 2035»; «abbiamo presentato»; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; date calcolate; importi e termini fuori dai campi di valore e di fonte; campi come `importo_saldo`, `data_fine`, `rischio`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, obblighi letti solo in testi incollati con parole e punto, periodi come scritti, evento di chiusura dichiarato o letto, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di saldi e date di fine calcolati, di stime del rischio e di chiusure dichiarate. Non verifica che il registro comprenda tutti gli obblighi né che i testi dicano quanto riportato. Nessuna eliminazione di documenti, presentazione o contatto con la Commissione, le agenzie o le autorità di gestione.

## Fonti ufficiali di partenza
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home): accesso ai documenti di riferimento dei programmi a gestione diretta.

Gli obblighi si leggono solo nel Grant Agreement, negli allegati e negli amendment incollati dall'utente; il portale è un punto di accesso.
