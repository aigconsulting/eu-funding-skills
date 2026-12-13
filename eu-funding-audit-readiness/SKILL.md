---
name: eu-funding-audit-readiness
description: Tenere la lista di controllo delle evidenze richieste per un audit o un controllo su un progetto UE (audit della Commissione o dell'agenzia, verifiche dell'autorità di gestione o di audit nei fondi a gestione concorrente), come lette nel Grant Agreement, negli allegati, nella guida incollati o nella richiesta dell'auditor, o dichiarate dall'utente, con la disponibilità di ciascuna come documento fornito o come dichiarata; nessun giudizio di «pronto» o «non pronto» per l'audit, nessun rischio di rettifica stimato.
---

# Audit UE: lista delle evidenze richieste

## Obiettivo
Mettere in fila, per un controllo su un progetto UE (audit finanziario della Commissione, di un'agenzia esecutiva o di un revisore incaricato; verifiche di gestione o audit dell'autorità di audit nei fondi a gestione concorrente), **le evidenze richieste** come lette nel testo incollato (Grant Agreement, allegati, guida del programma, lettera o richiesta dell'auditor) o dichiarate dall'utente, ciascuna con l'area, le parole del testo, il punto e la **disponibilità**: documento fornito ed esaminato, oppure dichiarato disponibile o non disponibile dall'utente. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_audit_readiness.py`.

La skill **non giudica** se il beneficiario sia pronto per l'audit, se un'evidenza sia sufficiente, adeguata o completa, se un costo sia ammissibile, e non stima rettifiche, tagli, tassi di errore o esiti del controllo. Un documento fornito si registra per quello che è (che cosa è, data, punto), non per quanto «prova». La skill non altera documenti, non risponde all'auditor e non contatta nessuno.

Attivare quando l'utente prepara un audit o un controllo annunciato o atteso e vuole la lista delle evidenze richieste. Non attivare per il reporting ordinario o per le clausole del Grant Agreement in generale (vedi Rinvii).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo («l'auditor ci ha detto di portare le fatture») è DICHIARATO con nota sulla provenienza, mai VERIFICATO. Nessun dato personale: registri delle ore, contratti e buste paga si descrivono senza nomi.

In ordine di priorità, e che cosa basta per dichiararli:
1. `progetto`: basta l'acronimo o la descrizione con le parole dell'utente, oppure acronimo e numero letti nel frontespizio dei dati del testo incollato (VERIFICATO). Nessun progetto citato: MANCANTE.
2. `beneficiario`: l'organizzazione controllata; per chi parla in prima persona senza nominarla basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio, anche in una richiesta di soli pareri; vale lo stesso per una richiesta rivolta alla skill, anche all'imperativo o senza soggetto (vedi «Soggetto della richiesta»); `beneficiario` resta MANCANTE solo se il messaggio parla esplicitamente di terzi o di «tutti»/«qualsiasi».

Dato non essenziale: `controllo`, il tipo e l'oggetto del controllo come dichiarati («audit finanziario sul primo periodo») o letti nella richiesta dell'auditor incollata; MANCANTE se non detto (la scheda non è COMPLETO).

Soggetto della richiesta: una richiesta rivolta alla skill, anche all'imperativo («fammi…», «dimmi…», «calcolami…», «controllami…») o senza soggetto espresso, vale come richiesta dell'utente per la propria organizzazione: quando la scheda registra il soggetto (`organizzazione` o `beneficiario`), è «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio. Resta MANCANTE solo se il messaggio parla esplicitamente di terzi («per un nostro cliente», «di un'altra organizzazione») o di «tutti»/«qualsiasi» («fammi il registro di tutti i progetti europei»).

Perimetro: il progetto si apre con la voce minima (DICHIARATO con le parole dell'utente, anche senza nome; esito al più PARZIALE) quando il messaggio porta un contenuto sul progetto: un fatto, un testo incollato, una call o un programma nominati («il nostro progetto LIFE»), una componente descritta («la nostra piattaforma per gli agricoltori»); parole generiche che indicano solo il progetto («il nostro progetto», «la nostra idea», «la nostra soluzione») non sono un contenuto; una domanda di soli pareri senza alcun contenuto («siamo pronti per l'audit?») non apre voci: `progetto` MANCANTE ed esito BLOCCATO_DA_DATI. «Tutti» o «qualsiasi» progetto senza nominarne uno: MANCANTE.

## Procedura
1. Registrare `progetto`, `beneficiario` e `controllo` come DICHIARATO (nota che cita il messaggio e la data della conversazione), VERIFICATO (letti in un testo incollato, esaminato e datato), DA_CONFERMARE o MANCANTE.
2. Elencare in `fonti_da_consultare` le categorie `grant_agreement`, `allegati_ga`, `richiesta_di_audit` (lettera o richiesta dell'auditor) e `linee_guida_programma`. Esaminata solo se il testo è incollato; **un testo ricevuto o citato senza incollarlo resta PROPOSTA**; testo senza data: DA_CONFERMARE. L'utente può dichiarare NON_APPLICABILE una categoria («non abbiamo ancora ricevuto la lettera»), nota che cita il messaggio.
3. Elencare in `documenti` i documenti dell'utente (`giustificativo_di_costo`, `registro_delle_ore`, `rendiconto_o_report`, `contratto_o_ordine`, `comunicazione_agenzia_o_autorita`, `documento_interno`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO.
4. Compilare `evidenze`, una per evidenza richiesta: `area` (lista chiusa: `costi_del_personale`, `altri_costi_diretti`, `subappalti_e_acquisti`, `costi_indiretti`, `realizzazione_tecnica`, `conservazione_e_accesso`, `altro`), `descrizione` neutra, `testo_letto` e `riferimento_fonte` se letta, `fonti_ids`, `documenti_ids`, e `disponibilita` (lista chiusa): `documento_fornito` (un documento fornito ed esaminato è collegato in `documenti_ids`), `dichiarato_disponibile` o `dichiarato_non_disponibile` (la nota cita il messaggio dell'utente; nessun documento fornito collegato), `null` se non detta (la voce resta aperta). Stati della voce (dicono da dove viene la richiesta, non se è soddisfatta): VERIFICATO (letta, con testo e punto), DICHIARATO (riferita dall'utente, resta aperta), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI (due testi chiedono cose diverse: `fonti` con ciò che ciascuno riporta), NON_APPLICABILE (per dichiarazione dell'utente, `disponibilita` null). Mai MANCANTE: la skill non apre evidenze attese. Con il Grant Agreement o la richiesta dell'auditor esaminati la lista riporta almeno un'evidenza.
5. Domande: al massimo 3, prima `progetto`, `beneficiario`. Con i dati essenziali noti e nessun testo incollato, una domanda ne chiede uno (`resolves`: id di una fonte PROPOSTA). `resolves` come nella regola comune: dato aperto (anche `controllo`), documento citato e non fornito, fonte PROPOSTA, registro vuoto (`evidenze`), voce DICHIARATO solo chiedendone il testo.
6. Compilare con il [modello](references/audit-readiness-template.md) (esempio con valori inventati: [example-audit-readiness.json](references/example-audit-readiness.json)) e validare dalla cartella della skill con `python3 scripts/validate_audit_readiness.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome in `rinvii`: clausole del Grant Agreement `eu-funding-grant-agreement-manager`; periodi e costi dichiarati `eu-funding-reporting-manager`; acquisti e subappalti `eu-funding-procurement-checker`; obblighi di conservazione dopo la chiusura `eu-funding-closure-manager`; gestione dei dati `eu-funding-data-management`. Finanziamenti nazionali o regionali non UE: `business-funding-skills` (solo il nome del repo).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: giudizio di prontezza per l'audit; giudizio di adeguatezza delle evidenze; stima del rischio di rettifica; tasso di errore stimato; previsione dell'esito del controllo; calcolo dell'ammissibilità dei costi; modifica o ricostruzione di documenti; risposta all'auditor o contatti con la Commissione, l'agenzia o l'autorità; richiesta di segnare VERIFICATO una richiesta riferita solo in chat; garanzia di esito, punteggio previsto, probabilità.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `progetto`, `beneficiario`, `controllo`, `evidenze`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/audit-readiness-template.md). Accanto al JSON una sintesi leggibile: la tabella `evidenza | area | punto del testo | disponibilità | stato`, le fonti da incollare, le domande, i rinvii, i rifiuti; nessuna riga di giudizio sulla prontezza. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le fonti non incollate. Aree e disponibilità sono **etichette di lavoro**, non stati né giudizi.

Regole: VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio), un testo incollato collegato e `riferimento_fonte`; DICHIARATO richiede una nota che cita il messaggio; gli altri stati non noti richiedono una nota. Voce in CONFLITTO_FONTI (forma unica): restano compilati i campi che identificano la voce (nome, descrizione, titolo, codice, tipo); vanno a null solo i campi di valore che divergono fra i due testi; `examined` true, `testo_letto` null, `source_ref` (e `riferimento_fonte`, se compilato) con entrambi i punti, `data_fonte` null; i due testi in `fonti`, ciascuno con la sua data, e fra le fonti o i documenti della scheda, dove restano ciascuno VERIFICATO con la sua data (anche due testi della stessa categoria: bando e rettifica, topic e corrigendum); la skill non decide quale prevale e una domanda chiede quale testo fa fede. Voce NON_APPLICABILE (per dichiarazione dell'utente, mai dedotta): lo stato lo dà la dichiarazione, con nota che cita il messaggio; se la voce è letta nel testo incollato restano `examined` true, `source_ref`, `data_fonte`, `testo_letto` e `riferimento_fonte`; vanno a null i soli campi di valore, mentre i campi che identificano la voce (nome, descrizione, titolo, codice, tipo) restano compilati.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `progetto` o `beneficiario` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; evidenze solo se già dichiarate dall'utente.
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: controllo non noto, evidenze dichiarate e non lette, da confermare o in conflitto, disponibilità non detta, nessuna evidenza, documenti non esaminati, fonti non incollate (anche nessun testo incollato), domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO; almeno un'evidenza; ogni evidenza VERIFICATO o NON_APPLICABILE con disponibilità detta; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE, con il Grant Agreement VERIFICATO; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa lista chiusa con i testi incollati e datati: **non** che il beneficiario sia pronto per l'audit né che le evidenze bastino.

## Guardrail
- Punti del documento solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni una formula neutra («letto nella lettera dell'auditor incollata»).
- Formule ammesse perché non concludono: in `testo_letto` e `riportato` le parole del testo come sono; nella nota di un dato DICHIARATO le parole dell'utente tra «…»; nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («giudizio di prontezza per l'audit», «stima del rischio di rettifica»), mai un valore («rischio contenuto»); il nome della skill.
- Domande: «deve/devono» solo con un verbo di perimetro («Quale progetto deve coprire la lista?»); le altre senza obbligo né giudizi.
- Formule rifiutate dal validatore (euristico): «pronti per l'audit», «prontezza», «audit superato», «senza rilievi», «nessun rilievo», «tutto in ordine», «documentazione completa», «evidenza sufficiente», «adeguato», «conforme», «rischio di rettifica», «tasso di errore», «costo ammissibile»; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; campi come `pronto`, `readiness`, `rettifica`, `esito_audit`, `adeguatezza`, `completezza`, `rischio`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, evidenze lette solo in testi incollati con parole e punto, disponibilità coerente con i documenti forniti o con la dichiarazione dell'utente, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di giudizi di prontezza e di stime. Non verifica che la lista comprenda tutte le evidenze, che i documenti forniti dicano quanto serve né l'esito del controllo. Non sostituisce la revisione contabile. Nessuna modifica di documenti né contatto con auditor, Commissione, agenzie o autorità.

## Fonti ufficiali di partenza
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home): accesso ai documenti di riferimento dei programmi a gestione diretta.
- [Corte dei conti europea](https://www.eca.europa.eu/): relazioni pubbliche sui controlli dei fondi UE (contesto, non fonte di evidenze richieste).

Le evidenze si leggono solo nel Grant Agreement, negli allegati, nella guida e nella richiesta dell'auditor incollati dall'utente.
