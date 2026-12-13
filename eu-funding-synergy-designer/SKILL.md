---
name: eu-funding-synergy-designer
description: Tenere il registro degli altri finanziamenti e delle voci di costo di un progetto UE, con importi, periodi e attribuzioni come dichiarati o letti, accanto alle regole su doppio finanziamento, cumulo, cofinanziamento e sinergie lette nel Grant Agreement e negli atti degli altri finanziamenti incollati; aritmetica solo su importi indicati, nessuna conclusione sul doppio finanziamento, nessuna combinazione raccomandata, nessun costo dichiarato ammissibile.
---

# Sinergie e doppio finanziamento UE: registro dei finanziamenti e dei costi con le regole lette

## Obiettivo
Mettere in fila, per un progetto UE, **gli altri finanziamenti e progetti** che lo riguardano (sovvenzioni UE, fondi a gestione concorrente, contributi nazionali, regionali o privati) e **le voci di costo** con importo, periodo e finanziamento a cui l'utente o il testo le attribuisce, come dichiarati o letti nei testi forniti (Grant Agreement, atti di concessione, piani finanziari, giustificativi), e accanto **le regole** su doppio finanziamento, cumulo, cofinanziamento, sinergie e trasferimenti, tracciabilità come lette nel Grant Agreement, negli atti degli altri finanziamenti o nelle linee guida incollati. Il collegamento fra una voce di costo e i finanziamenti è solo un rimando neutro; le somme fra importi indicati si mostrano come aritmetica sui valori indicati. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_synergy_designer.py`.

La skill **non conclude** che ci sia o non ci sia doppio finanziamento, non dice se un cumulo sia consentito, non raccomanda combinazioni né ripartizioni dei costi fra finanziamenti, non dichiara ammissibile un costo, non interpreta le regole e non qualifica gli aiuti di Stato.

Attivare quando l'utente vuole il quadro dei finanziamenti e dei costi del suo progetto con le regole lette che li riguardano. Non attivare per la ricerca di altre opportunità, per lo screening degli aiuti di Stato o per il budget della proposta (vedi Rinvii).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo («la Regione dice che il contributo copre solo le opere») è DICHIARATO con nota sulla provenienza, mai VERIFICATO. Nessun dato personale: persone per ruolo; beneficiari ed enti come organizzazioni.

In ordine di priorità, e che cosa basta per dichiararli:
1. `progetto`: basta l'acronimo o la descrizione del progetto con le parole dell'utente, oppure acronimo e numero letti nel frontespizio del testo incollato (VERIFICATO). Nessun progetto citato: MANCANTE.
2. `beneficiario`: l'organizzazione che riceve i finanziamenti; per chi parla in prima persona senza nominarla basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio, anche in una richiesta di soli pareri; vale lo stesso per una richiesta rivolta alla skill, anche all'imperativo o senza soggetto (vedi «Soggetto della richiesta»); `beneficiario` resta MANCANTE solo se il messaggio parla esplicitamente di terzi o di «tutti»/«qualsiasi».

Soggetto della richiesta: una richiesta rivolta alla skill, anche all'imperativo («fammi…», «dimmi…», «calcolami…», «controllami…») o senza soggetto espresso, vale come richiesta dell'utente per la propria organizzazione: quando la scheda registra il soggetto (`organizzazione` o `beneficiario`), è «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio. Resta MANCANTE solo se il messaggio parla esplicitamente di terzi («per un nostro cliente», «di un'altra organizzazione») o di «tutti»/«qualsiasi» («fammi il registro di tutti i progetti europei»).

Perimetro: un progetto richiamato anche senza nome apre la scheda; un finanziamento o un costo citato anche senza importo apre una voce DICHIARATO; una richiesta di soli pareri senza progetto («posso cumulare LIFE e FESR?») non apre voci: `progetto` MANCANTE ed esito BLOCCATO_DA_DATI. «Tutti» o «qualsiasi» progetto senza nominarne uno: MANCANTE.

## Procedura
1. Registrare `progetto` e `beneficiario` come DICHIARATO (nota che cita il messaggio e la data della conversazione), VERIFICATO (letti in un testo incollato, esaminato e datato), DA_CONFERMARE o MANCANTE.
2. Elencare in `fonti_da_consultare` le categorie `grant_agreement`, `atto_altro_finanziamento` e `linee_guida_programma`. Esaminata solo se il testo è incollato; **un testo scaricato o citato senza incollarlo resta PROPOSTA**; testo senza data: DA_CONFERMARE. L'utente può dichiarare NON_APPLICABILE una categoria («non usiamo guide oltre al decreto»), nota che cita il messaggio: la skill non lo deduce.
3. Elencare in `documenti` i documenti dell'utente (`atto_di_concessione`, `budget_o_piano_finanziario`, `fattura_o_giustificativo`, `documento_interno`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO.
4. Compilare:
   - `regole`: `tema` (lista chiusa: `doppio_finanziamento`, `cumulo`, `cofinanziamento`, `sinergie_e_trasferimenti`, `tracciabilita_e_documentazione`, `altro`), `descrizione` neutra, `testo_letto`, `riferimento_fonte`. **Solo lette** in un testo incollato (VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE per dichiarazione), mai dichiarate né scritte a memoria. Con il Grant Agreement esaminato, almeno una regola.
   - `finanziamenti`: `descrizione` neutra, `programma_o_ente`, `periodo` e `importo` come detti o scritti (o `null`), `numero` (il numero che compare nell'importo, mai ricavato) e `unita` (`euro`, `altro`), `testo_letto` e `riferimento_fonte` se letto. Stati: VERIFICATO (letto), DICHIARATO (resta aperto finché non si legge nell'atto incollato o in un documento fornito), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI (valori null, ciò che ciascun testo riporta in `fonti`), NON_APPLICABILE. Mai MANCANTE.
   - `voci_di_costo`: gli stessi campi senza `programma_o_ente`, più `finanziamenti_ids` (id dei finanziamenti a cui l'utente o il testo attribuisce la voce: rimando neutro, mai un'attribuzione decisa dalla skill). Stessi stati.
   - `aritmetica`: solo fra valori DICHIARATO o VERIFICATO dello stesso registro (finanziamenti con finanziamenti, voci con voci) e della stessa unità, con il risultato ricalcolato; la descrizione dice «aritmetica sui valori indicati» e non confronta il risultato con regole, limiti o costi totali; nessuna operazione in una scheda bloccata.
5. Domande: al massimo 3, prima `progetto`, `beneficiario`. Con i dati essenziali noti e nessun testo incollato, una domanda ne chiede uno (`resolves`: id di una fonte PROPOSTA). `resolves` come nella regola comune: dato aperto, documento citato e non fornito, fonte PROPOSTA, registro vuoto (`finanziamenti`, `voci_di_costo`), voce DICHIARATO solo chiedendone il documento («Può incollare il decreto di concessione del contributo regionale?»).
6. Compilare con il [modello](references/synergy-designer-template.md) (esempio con valori inventati: [example-synergy-designer.json](references/example-synergy-designer.json)) e validare dalla cartella della skill con `python3 scripts/validate_synergy_designer.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome in `rinvii`: screening degli aiuti di Stato e del cumulo degli aiuti `eu-funding-state-aid-checker` (il cumulo degli aiuti non coincide con il doppio finanziamento); clausole del Grant Agreement in generale `eu-funding-grant-agreement-manager`; controllo del budget e dei costi `eu-funding-financial-checker`; rendicontazione `eu-funding-reporting-manager`; ricerca di altri programmi `eu-funding-programme-finder`. Finanziamenti non UE: `business-funding-skills` (solo il nome del repo). Interpretazione giuridica delle regole e pareri dell'autorità di gestione o dell'agenzia: in `not_covered` (consulente, autorità di gestione o agenzia).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: conclusione sul doppio finanziamento; giudizio sul cumulo; raccomandazione di una combinazione di finanziamenti; attribuzione di un costo a un finanziamento decisa dalla skill; giudizio di ammissibilità dei costi; interpretazione giuridica delle regole; richiesta di segnare VERIFICATO un finanziamento o un costo detto solo in chat o riferito da un terzo; garanzia di esito, punteggio previsto, probabilità di successo.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `progetto`, `beneficiario`, `regole`, `finanziamenti`, `voci_di_costo`, `aritmetica`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/synergy-designer-template.md). Accanto al JSON una sintesi leggibile: le regole lette con il punto, la tabella `finanziamento | programma o ente | periodo come scritto | importo come scritto | stato`, la tabella `voce di costo | periodo | importo | finanziamenti indicati | stato`, le operazioni aritmetiche dichiarate come tali, le fonti da incollare, le domande, i rinvii, i rifiuti; nessuna colonna di rischio, sovrapposizione o allocazione consigliata. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le fonti non incollate. Temi e unità sono **etichette di lavoro**, non stati.

Regole e voci: VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio), un testo incollato o un documento fornito collegato e `riferimento_fonte`; in una voce letta i numeri di periodo e importo compaiono nel testo letto; DICHIARATO richiede una nota che cita il messaggio; gli altri stati non noti richiedono una nota. Voce in CONFLITTO_FONTI: `examined` true, `source_ref` con entrambi i punti, `data_fonte` null, valori null, i due testi in `fonti` ciascuno con la sua data; la skill non decide quale prevale (anche per un atto successivo) e una domanda chiede quale testo fa fede.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `progetto` o `beneficiario` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; finanziamenti e voci solo se già dichiarati; nessuna aritmetica.
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: regole da confermare o in conflitto, finanziamenti o voci dichiarati e non letti, nessun finanziamento registrato, documenti non esaminati, fonti non incollate (anche nessun testo incollato), domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO; almeno un finanziamento; regole, finanziamenti e voci VERIFICATO o NON_APPLICABILE; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE, con il Grant Agreement VERIFICATO; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa registro chiuso con i testi incollati e datati: **non** che il doppio finanziamento sia escluso né che un cumulo sia consentito.

## Guardrail
- Punti del documento (articolo, paragrafo, allegato, Annex) solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni una formula neutra («letto nel decreto incollato»).
- Formule ammesse perché non concludono: in `testo_letto` e `riportato` le parole del testo come sono (anche «non possono beneficiare di un altro finanziamento»); in `periodo`, `importo` e `programma_o_ente` il valore come detto o scritto; nella nota di un dato DICHIARATO le parole dell'utente tra «…»; descrizioni neutre di una regola letta («divieto di dichiarare costi già coperti da un altro contributo, come scritto»); nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («conclusione sul doppio finanziamento», «giudizio sul cumulo»), mai un valore.
- Domande: «deve/devono» solo con un verbo di perimetro («Quale progetto deve coprire il registro?»); le altre senza obbligo né giudizi.
- Formule rifiutate dal validatore (euristico): «nessun doppio finanziamento», «non c'è doppio finanziamento», «doppio finanziamento escluso» o «presente», «nessuna sovrapposizione», «il cumulo è consentito» o «vietato», «combinazione consigliata», «potete combinare», «potete cumulare», «è complementare», «è compatibile», «finanziato due volte» detto dalla skill, «il costo è ammissibile»; «si interpreta», «in sostanza», «significa che»; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; importi e percentuali fuori dai campi di valore e di fonte; campi come `rischio`, `sovrapposizione`, `compatibilita`, `cumulabilita`, `combinazione`, `esito`, `allocazione_consigliata`, `ammissibilita`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, regole solo lette, finanziamenti e voci con periodo e importo come scritti, aritmetica ricalcolata sui soli valori indicati, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di conclusioni sul doppio finanziamento o sul cumulo e di combinazioni raccomandate. Non verifica che il registro comprenda tutti i finanziamenti e i costi, se due voci si sovrappongano né che i testi dicano quanto riportato. Non sostituisce il consulente né le verifiche dell'agenzia, della Commissione o dell'autorità di gestione. Nessun accesso a banche dati o portali e nessun contatto con enti finanziatori.

## Fonti ufficiali di partenza
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home): accesso ai modelli di Grant Agreement dei programmi a gestione diretta.
- [EUR-Lex](https://eur-lex.europa.eu/): testi dei regolamenti dei programmi, da incollare se l'utente li usa.

Le regole si leggono solo nei testi incollati dall'utente; i portali sono punti di accesso.
