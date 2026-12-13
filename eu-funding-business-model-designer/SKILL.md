---
name: eu-funding-business-model-designer
description: Registro degli elementi del modello di sfruttamento e di adozione dei risultati di un progetto UE (clienti o utenti, proposta di valore, canali, relazioni, ricavi o coperture, costi, partner, risorse e attività chiave) come dichiarati dall'utente o letti nei testi incollati, con il segmento e i numeri come detti o scritti e caselle PROPOSTA vuote per gli elementi di base. Nessuna stima di mercato, prezzo, ricavo o quota, nessun punto di pareggio, nessun giudizio di sostenibilità economica.
---

# Modello di sfruttamento e di adozione dei risultati UE: elementi come dichiarati o letti

## Obiettivo
Mettere in fila, per una proposta o un progetto UE, **gli elementi del modello** con cui i risultati arrivano a chi li usa e si sostengono: clienti o utenti, proposta di valore, canali, relazioni, ricavi o coperture, costi, partner, risorse e attività chiave, **come dichiarati dall'utente o letti** nei testi che incolla: il topic o la call, la proposta, il piano di sfruttamento, studi o dati di mercato, lettere di interesse. Utilizzatore, acquirente e finanziatore restano distinti come detti o scritti; un servizio pubblico o non profit non viene trasformato in vendita commerciale. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_business_model_designer.py`.

La skill propone solo la struttura: caselle PROPOSTA vuote per gli elementi di base da compilare. **Non** stima dimensioni o quote di mercato (TAM, SAM, SOM), prezzi, ricavi, margini o punti di pareggio, **non** dà per validata una domanda o una disponibilità a pagare e **non** dice che il modello sia sostenibile, redditizio o competitivo.

Attivare quando l'utente vuole documentare il modello di sfruttamento o di adozione dei risultati del proprio progetto. Non attivare per la sostenibilità dopo il finanziamento, per la replicazione in altri contesti o per il piano di disseminazione (vedi Rinvii).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo («un distributore ci ha detto che lo comprerebbe») è DICHIARATO con nota sulla provenienza, mai VERIFICATO (serve la lettera incollata). Nessun dato personale: persone per ruolo, enti come organizzazioni.

In ordine di priorità, e che cosa basta per dichiararli:
1. `progetto`: basta l'acronimo o la descrizione della proposta o del progetto con le parole dell'utente, oppure il titolo letto nel testo incollato (VERIFICATO). Nessun progetto citato: MANCANTE.
2. `organizzazione`: l'organizzazione proponente o beneficiaria; per chi parla in prima persona senza nominarla basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio, anche in una richiesta di soli pareri; vale lo stesso per una richiesta rivolta alla skill, anche all'imperativo o senza soggetto (vedi «Soggetto della richiesta»); `organizzazione` resta MANCANTE solo se il messaggio parla esplicitamente di terzi o di «tutti»/«qualsiasi».

Soggetto della richiesta: una richiesta rivolta alla skill, anche all'imperativo («fammi…», «dimmi…», «calcolami…», «controllami…») o senza soggetto espresso, vale come richiesta dell'utente per la propria organizzazione: quando la scheda registra il soggetto (`organizzazione` o `beneficiario`), è «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio. Resta MANCANTE solo se il messaggio parla esplicitamente di terzi («per un nostro cliente», «di un'altra organizzazione») o di «tutti»/«qualsiasi» («fammi il registro di tutti i progetti europei»).

Perimetro: il progetto si apre con la voce minima (DICHIARATO con le parole dell'utente, anche senza nome; esito al più PARZIALE) quando il messaggio porta un contenuto sul progetto: un fatto, un testo incollato, una call o un programma nominati («il nostro progetto LIFE»), una componente descritta («la nostra piattaforma per gli agricoltori»); parole generiche che indicano solo il progetto («il nostro progetto», «la nostra idea», «la nostra soluzione») non sono un contenuto; un elemento detto dall'utente apre una voce DICHIARATO; una domanda di soli pareri senza alcun contenuto («il nostro modello regge?») non apre voci: `progetto` MANCANTE ed esito BLOCCATO_DA_DATI.

## Procedura
1. Registrare `progetto` e `organizzazione` come DICHIARATO (nota che cita il messaggio e la data della conversazione), VERIFICATO (letti in un testo incollato, esaminato e datato), DA_CONFERMARE o MANCANTE.
2. Elencare in `fonti_da_consultare` le categorie `call_o_topic` (call o topic con le richieste sullo sfruttamento) e `proposta`. Esaminata solo se il testo è incollato; **un testo scaricato o citato senza incollarlo resta PROPOSTA**; testo senza data: DA_CONFERMARE. L'utente può dichiarare NON_APPLICABILE una categoria («la proposta non è ancora scritta»), nota che cita il messaggio: la skill non lo deduce.
3. Elencare in `documenti` i documenti dell'utente (`piano_di_sfruttamento`, `studio_o_dato_di_mercato`, `lettera_di_interesse`, `documento_interno`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO.
4. Compilare `elementi`: `elemento` (`clienti_o_utenti`, `proposta_di_valore`, `canali`, `relazioni`, `ricavi_o_coperture`, `costi`, `partner_chiave`, `risorse_chiave`, `attivita_chiave`, `altro`), `descrizione` come detta o scritta, `segmento` come detto o scritto (o `null`), `testo_letto` e `riferimento_fonte` se letto. Numeri (quote, prezzi, costi): in un elemento letto compaiono nel testo letto, in uno dichiarato nella citazione «…» dell'utente; la skill non ne aggiunge. Stati: VERIFICATO, DICHIARATO (chiude la voce), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE (per dichiarazione dell'utente, per esempio nessun ricavo in un servizio gratuito), PROPOSTA (casella vuota: `descrizione` e `segmento` null, nota che dice che è da compilare). Nella scheda operativa compaiono almeno `clienti_o_utenti`, `proposta_di_valore`, `ricavi_o_coperture` e `costi`.
5. Domande: al massimo 3, prima `progetto`, `organizzazione`. `resolves` come nella regola comune: dato aperto, documento citato e non fornito, fonte PROPOSTA, registro vuoto (`elementi`), voce DICHIARATO solo chiedendone il testo o il documento; mai una casella PROPOSTA né una voce chiusa da un testo letto.
6. Compilare con il [modello](references/business-model-designer-template.md) (esempio con valori inventati: [example-business-model-designer.json](references/example-business-model-designer.json)) e validare dalla cartella della skill con `python3 scripts/validate_business_model_designer.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome in `rinvii`: sostenibilità dopo il finanziamento `eu-funding-sustainability-planner`; replicazione e trasferimento in altri contesti `eu-funding-replication-scaling`; disseminazione e sfruttamento dei risultati `eu-funding-dissemination-planner`; proprietà intellettuale dei risultati `eu-funding-ipr-manager`; portatori di interesse e utenti `eu-funding-stakeholder-analysis`; costi e benefici `eu-funding-cost-benefit-analysis`; bilancio del progetto `eu-funding-budget-builder`. Finanziamenti non UE e piani d'impresa: `business-funding-skills` (solo il nome del repo). Analisi di mercato, piano finanziario e consulenza fiscale: in `not_covered` (consulente, commercialista).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: stima della dimensione del mercato; stima di prezzi o ricavi; stima della quota di mercato; calcolo del punto di pareggio; giudizio di sostenibilità economica del modello; domanda data per validata senza evidenza; richiesta di segnare VERIFICATO un elemento detto solo in chat o riferito da un terzo; garanzia di esito, punteggio previsto, probabilità di successo.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `progetto`, `organizzazione`, `elementi`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/business-model-designer-template.md). Accanto al JSON una sintesi leggibile: la tabella `elemento | segmento | come detto o scritto | stato`, le caselle PROPOSTA da compilare, le fonti da incollare, le domande, i rinvii, i rifiuti; nessuna colonna di mercato, prezzo stimato, ricavo previsto o sostenibilità. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le caselle di elemento vuote e per le fonti non incollate. Gli elementi sono **etichette di lavoro**, non stati.

VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio), un testo incollato o un documento fornito collegato e `riferimento_fonte`; DICHIARATO richiede una nota che cita il messaggio (con la citazione «…» se porta numeri); gli altri stati non noti richiedono una nota. Voce in CONFLITTO_FONTI (forma unica): restano compilati i campi che identificano la voce (nome, descrizione, titolo, codice, tipo); vanno a null solo i campi di valore che divergono fra i due testi; `examined` true, `testo_letto` null, `source_ref` (e `riferimento_fonte`, se compilato) con entrambi i punti, `data_fonte` null; i due testi in `fonti`, ciascuno con la sua data, e fra le fonti o i documenti della scheda, dove restano ciascuno VERIFICATO con la sua data (anche due testi della stessa categoria: bando e rettifica, topic e corrigendum); la skill non decide quale prevale (anche per una versione successiva) e una domanda chiede quale testo fa fede.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `progetto` o `organizzazione` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; elementi solo se già dichiarati o letti (nessuna PROPOSTA).
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: caselle PROPOSTA, elementi da confermare o in conflitto, documenti non esaminati, fonti non incollate (anche nessun testo incollato), domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO; gli elementi di base presenti; elementi VERIFICATO, DICHIARATO o NON_APPLICABILE; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa registro ordinato con i testi incollati e datati: **non** che il modello sia sostenibile né che i risultati saranno adottati.

## Guardrail
- Punti del documento (capitolo, sezione, paragrafo, Annex) solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni una formula neutra («letto nel piano di sfruttamento fornito»).
- Formule ammesse perché non concludono: in `testo_letto` e `riportato` le parole del testo come sono (anche «a market of 2 billion euro»); nella nota di un dato DICHIARATO le parole dell'utente tra «…», anche con i suoi obiettivi; descrizioni neutre di un elemento («quota annuale per azienda aderente, come scritta nel piano»); nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («stima della dimensione del mercato», «calcolo del punto di pareggio»), mai un valore.
- Domande: «deve/devono» solo con un verbo di perimetro («Quale progetto deve coprire il registro?»); le altre senza obbligo né giudizi.
- Formule rifiutate dal validatore (euristico): «TAM», «mercato stimato», «mercato di 2 miliardi», «quota di mercato raggiungibile», «punto di pareggio», «prezzo di mercato», «ricavi attesi», «il modello è economicamente sostenibile», «redditizio», «domanda validata»; giudizi di qualità; effetti promessi al futuro fuori dalle citazioni; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; importi e percentuali fuori dai campi di valore e di fonte; campi come `dimensione_mercato`, `quota_di_mercato`, `ricavi_stimati`, `break_even`, `sostenibilita_economica`, `valutazione`, `esito`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, elementi con i numeri come detti o scritti, presenza degli elementi di base, caselle PROPOSTA vuote, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di stime di mercato, prezzo, ricavo o quota e di giudizi di sostenibilità economica. Non verifica che il modello sia completo o coerente né che i testi dicano quanto riportato.

## Fonti ufficiali di partenza
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home): accesso ai topic e alle loro richieste sullo sfruttamento dei risultati.
- [EIC](https://eic.ec.europa.eu/): accesso ai bandi dello European Innovation Council.

Gli elementi si leggono solo nei testi incollati dall'utente o si registrano come dichiarati; i portali sono punti di accesso.
