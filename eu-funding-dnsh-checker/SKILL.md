---
name: eu-funding-dnsh-checker
description: Tenere il registro DNSH (Do No Significant Harm) di un progetto o di una proposta su una call o misura UE, con i sei obiettivi ambientali, quanto l'utente dichiara per ciascuno e quanto si legge nella documentazione incollata (call o avviso, guida DNSH del programma o della misura, autovalutazione, evidenze); nessuna conclusione sul rispetto del principio, nessun criterio tecnico di vaglio a memoria, nessuna classificazione di tassonomia decisa dalla skill.
---

# DNSH: registro dei sei obiettivi con le regole lette

## Obiettivo
Mettere in fila, per un progetto o una proposta su una call, un avviso o una misura UE che richiama il principio «non arrecare un danno significativo» (DNSH), **le regole DNSH** come lette nel testo incollato (call o avviso, guida DNSH del programma o della misura, modello di autovalutazione) e **il registro dei sei obiettivi ambientali**, con quanto l'utente dichiara per ciascuno e quanto si legge nell'autovalutazione compilata e nelle evidenze fornite. Il collegamento fra un obiettivo e le regole lette è solo un rimando neutro. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_dnsh_checker.py`.

La skill **non conclude** che il progetto rispetti o non rispetti il DNSH, non giudica se un danno sia significativo, non applica criteri tecnici di vaglio a memoria (li riporta solo come letti), non classifica attività secondo la tassonomia, non giudica se evidenze o misure di mitigazione siano sufficienti e non decide se un obiettivo sia pertinente: lo dichiara l'utente.

Attivare quando l'utente vuole preparare o rivedere il registro DNSH della sua proposta o del suo progetto. Non attivare per progettare l'intervento, per l'impatto del progetto o per una consulenza ambientale (vedi Rinvii).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo («il consulente ambientale dice che è tutto a posto») è DICHIARATO con nota sulla provenienza, mai VERIFICATO. Nessun dato personale: tecnici e firmatari si indicano per ruolo.

In ordine di priorità, e che cosa basta per dichiararli:
1. `progetto`: basta l'acronimo o la descrizione del progetto o della proposta con le parole dell'utente, oppure il titolo letto nel testo incollato (VERIFICATO). Nessun progetto citato: MANCANTE.
2. `call_o_misura`: la call, il topic, l'avviso o la misura che richiama il DNSH; basta il nome o il codice detto dall'utente (DICHIARATO); un programma nominato («PNRR», «LIFE», «Horizon Europe») basta come `call_o_misura` DICHIARATO a livello di programma, con nota che cita il messaggio (le regole si leggono poi nell'avviso o nella guida incollati) o il titolo letto nel testo incollato (VERIFICATO, il titolo vale come punto). Nessuna call o misura citata: MANCANTE.

Soggetto della richiesta: una richiesta rivolta alla skill, anche all'imperativo («fammi…», «dimmi…», «calcolami…», «controllami…») o senza soggetto espresso, vale come richiesta dell'utente per la propria organizzazione: quando la scheda registra il soggetto (`organizzazione` o `beneficiario`), è «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio. Resta MANCANTE solo se il messaggio parla esplicitamente di terzi («per un nostro cliente», «di un'altra organizzazione») o di «tutti»/«qualsiasi» («fammi il registro di tutti i progetti europei»).

Perimetro: il progetto si apre con la voce minima (DICHIARATO con le parole dell'utente, anche senza nome; esito al più PARZIALE) quando il messaggio porta un contenuto sul progetto: un fatto, un testo incollato, una call o un programma nominati («il nostro progetto LIFE»), una componente descritta («la nostra piattaforma per gli agricoltori»); parole generiche che indicano solo il progetto («il nostro progetto», «la nostra idea», «la nostra soluzione») non sono un contenuto; un obiettivo di cui l'utente dice qualcosa apre la sua voce DICHIARATO; una domanda di soli pareri senza alcun contenuto («il nostro progetto rispetta il DNSH?») non apre voci: `progetto` MANCANTE ed esito BLOCCATO_DA_DATI. «Tutti» o «qualsiasi» progetto o misura senza nominarne uno: MANCANTE.

## Procedura
1. Registrare `progetto` e `call_o_misura` come DICHIARATO (nota che cita il messaggio e la data della conversazione), VERIFICATO (letti in un testo incollato, esaminato e datato), DA_CONFERMARE o MANCANTE.
2. Elencare in `fonti_da_consultare` le categorie `call_o_avviso`, `guida_dnsh` (guida DNSH del programma o della misura) e `modello_autovalutazione`. Esaminata solo se il testo è incollato; **un testo scaricato o citato senza incollarlo resta PROPOSTA**; testo senza data: DA_CONFERMARE. L'utente può dichiarare NON_APPLICABILE una categoria («non c'è un modello a parte»), nota che cita il messaggio: la skill non lo deduce.
3. Elencare in `documenti` i documenti dell'utente (`autovalutazione_compilata`, `evidenza_ambientale`, `documento_interno`, `altro`). Citato e non fornito: `fornito` false, mai VERIFICATO.
4. Compilare:
   - `regole`: `tema` (lista chiusa: `principio_dnsh`, `autovalutazione`, `evidenze_richieste`, `criteri_letti`, `altro`), `descrizione` neutra, `testo_letto` (anche criteri tecnici, soglie e importi come scritti), `riferimento_fonte`. **Solo lette** in un testo incollato (VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE per dichiarazione), mai dichiarate né scritte a memoria. Con la call o l'avviso esaminato, almeno una regola.
   - `obiettivi`: una voce per ciascuno dei sei obiettivi (lista chiusa: `mitigazione_dei_cambiamenti_climatici`, `adattamento_ai_cambiamenti_climatici`, `acque_e_risorse_marine`, `economia_circolare`, `prevenzione_e_riduzione_inquinamento`, `biodiversita_ed_ecosistemi`), con `descrizione` neutra, `evidenze_indicate` come nominate nel testo o dall'utente, `regole_ids` (rimando neutro alle regole lette), `testo_letto` e `riferimento_fonte` se letto nell'autovalutazione o in un'evidenza fornita. Stati: VERIFICATO (letto), DICHIARATO (detto in chat: resta aperto finché l'autovalutazione o l'evidenza non è fornita), MANCANTE (l'utente non ne dice nulla e nessun testo ne parla: tutti i campi vuoti), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE (solo per dichiarazione dell'utente, anche se si legge nell'autovalutazione). Nella scheda operativa tutti e sei gli obiettivi; nella scheda bloccata solo quelli già dichiarati.
5. Domande: al massimo 3, prima `progetto`, `call_o_misura`. Con i dati essenziali noti e nessun testo incollato, una domanda ne chiede uno (`resolves`: id di una fonte PROPOSTA). `resolves` come nella regola comune: dato aperto (anche un obiettivo MANCANTE), documento citato e non fornito, fonte PROPOSTA, registro vuoto (`obiettivi`), obiettivo DICHIARATO solo chiedendone il documento («Può fornire l'autovalutazione compilata?»).
6. Compilare con il [modello](references/dnsh-checker-template.md) (esempio con valori inventati: [example-dnsh-checker.json](references/example-dnsh-checker.json)) e validare dalla cartella della skill con `python3 scripts/validate_dnsh_checker.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome in `rinvii`: progettazione dell'intervento `eu-funding-project-designer`; valutazione dell'impatto `eu-funding-impact-assessment`; sostenibilità dopo il finanziamento `eu-funding-sustainability-planner`; requisiti della call in generale `eu-funding-eligibility-checker`. Misure nazionali o regionali non UE: `business-funding-skills` (solo il nome del repo). Valutazione ambientale tecnica, autorizzazioni ambientali, lettura giuridica della tassonomia: in `not_covered` (professionista abilitato o autorità competente).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: conclusione sul rispetto del DNSH; giudizio di danno significativo; criterio tecnico di vaglio a memoria; classificazione di tassonomia; giudizio sul contributo sostanziale; giudizio sulle evidenze o sulle misure di mitigazione; scelta degli obiettivi pertinenti; richiesta di segnare VERIFICATO un obiettivo detto solo in chat o riferito da un terzo; garanzia di esito, punteggio previsto, probabilità di successo.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `progetto`, `call_o_misura`, `regole`, `obiettivi`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/dnsh-checker-template.md). Accanto al JSON una sintesi leggibile: le regole lette con il punto, la tabella `obiettivo | quanto dichiarato o letto | evidenze indicate | regole collegate | stato`, le fonti da incollare, le domande, i rinvii, i rifiuti; nessuna colonna di esito DNSH. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; la skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le fonti non incollate. Temi e obiettivi sono **etichette di lavoro**, non stati né esiti.

Regole: VERIFICATO richiede `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio), un testo incollato collegato e `riferimento_fonte`; DICHIARATO richiede una nota che cita il messaggio; gli altri stati non noti richiedono una nota. Voce in CONFLITTO_FONTI: `examined` true, `source_ref` con entrambi i punti, `data_fonte` null, `evidenze_indicate` null, i due testi in `fonti` ciascuno con la sua data; la skill non decide quale prevale (anche se uno è una versione successiva) e una domanda chiede quale testo fa fede.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `progetto` o `call_o_misura` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- Scheda bloccata: fonti elencate per categoria come PROPOSTA se non incollate; obiettivi solo se già dichiarati (nessuna voce MANCANTE aperta dalla skill).
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: regole da confermare o in conflitto, obiettivi dichiarati, mancanti o non letti, documenti non esaminati, fonti non incollate (anche nessun testo incollato), domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO; sei obiettivi VERIFICATO o NON_APPLICABILE; regole VERIFICATO o NON_APPLICABILE; documenti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE, con la call o l'avviso VERIFICATO; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa registro chiuso con i testi incollati e datati: **non** che il progetto rispetti il DNSH.

## Guardrail
- Punti del documento (articolo, sezione, riga della tabella, Annex) solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni una formula neutra («letto nell'autovalutazione fornita»). Il titolo dell'avviso vale come punto solo per `call_o_misura` e `progetto`.
- Formule ammesse perché non concludono: in `testo_letto` e `riportato` le parole del testo come sono (anche criteri tecnici e soglie letti, «non arreca danno significativo» scritto nell'autovalutazione); in `evidenze_indicate` l'evidenza come nominata; nella nota di un dato DICHIARATO le parole dell'utente tra «…»; descrizioni neutre di una regola letta («richiesta di rispettare il principio DNSH nei progetti finanziati»); i nomi dei sei obiettivi; nei motivi di `refused` e `not_covered` e in `outcome_reason` il nome del tema rifiutato («conclusione sul rispetto del DNSH», «classificazione di tassonomia»), mai un valore.
- Domande: «deve/devono» solo con un verbo di perimetro («Quale progetto deve coprire il registro DNSH?»); le altre senza obbligo né giudizi.
- Formule rifiutate dal validatore (euristico): «il progetto rispetta il DNSH», «DNSH rispettato», «non arreca danno significativo», «nessun danno significativo», «danno significativo escluso», «allineato alla tassonomia», «contributo sostanziale dimostrato», «evidenze sufficienti», «misure efficaci», «obiettivo non pertinente» detto dalla skill; «in sostanza», «significa che»; «deve», «dovete»; consigli, garanzie, punteggi, probabilità; importi e percentuali fuori dai campi di valore e di fonte; campi come `danno`, `tassonomia`, `allineamento`, `contributo_sostanziale`, `conformita`, `esito_dnsh`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, regole solo lette, registro dei sei obiettivi (uno per voce, tutti nella scheda operativa), evidenze come scritte, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di conclusioni sul DNSH e sulla tassonomia. Non verifica che i testi dicano quanto riportato, quale regime DNSH si applichi né che le evidenze esistano. Non sostituisce la valutazione ambientale di un tecnico abilitato né la verifica dell'autorità competente. Nessun contatto con Commissione, agenzie o autorità di gestione.

## Fonti ufficiali di partenza
- [Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home): accesso ai documenti delle call a gestione diretta.
- [EUR-Lex](https://eur-lex.europa.eu/): testi della normativa UE richiamata dalla call o dalla misura, da incollare se l'utente indica che si applica.

Regole e criteri si leggono solo nei testi incollati dall'utente; i portali sono punti di accesso.
