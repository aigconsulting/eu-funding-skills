---
name: eu-funding-similar-projects-finder
description: Trovare progetti già finanziati con fondi europei, nazionali o regionali vicini al progetto descritto dall'utente; con gli strumenti di ricerca e lettura web dell'ambiente cerca nelle banche dati ufficiali (CORDIS, Kohesio, OpenCoesione, KEEP, banche dati dei programmi) e registra ogni progetto solo dopo averne letto la scheda; per ciascuno riporta i campi come scritti, il fondo o programma e un giudizio motivato (vicino, parziale, diverso) con lo spunto che offre, senza scartare i progetti diversi; nessun progetto, importo o beneficiario a memoria, nessuna graduatoria né giudizio di finanziabilità.
---

# Progetti già finanziati vicini al progetto dell'utente: ricerca, registro e giudizio motivato

## Obiettivo
Trovare e mettere in fila, per il progetto che l'utente descrive (settore, tipo di intervento, obiettivo, territorio), **i progetti già finanziati** con fondi europei, nazionali o regionali che la skill trova e legge nelle banche dati ufficiali con gli strumenti di ricerca e lettura web dell'ambiente, che l'utente incolla o che nomina, con titolo, identificativo, programma o fondo, periodo, importo, beneficiario (un ente, mai una persona) e luogo **come scritti o detti**. Per ogni progetto letto la skill dà un **giudizio motivato** rispetto al progetto dell'utente (`vicino`, `parziale`, `diverso`) e lo **spunto** che offre. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_similar_projects_finder.py`.

I progetti `diverso` **non si scartano**: un corso finanziato dal Fondo sociale europeo accanto a un investimento in macchinari, o una ricerca Horizon accanto a un acquisto di impianti, possono suggerire all'utente di aggiornare l'idea progettuale o di presentare un altro progetto. Lo spunto lo dice.

La skill **non** trova progetti a memoria, **non** completa importi o beneficiari, **non** dice se il progetto dell'utente sarà finanziato né con quale probabilità, **non** ordina i progetti in una graduatoria di qualità o di successo, **non** calcola medie e **non** riporta nomi di persone.

Attivare quando l'utente vuole sapere quali progetti simili al suo sono già stati finanziati, cercare riferimenti per scrivere la proposta, o capire quali altri tipi di intervento sono stati finanziati nel suo settore. Non attivare per il solo registro delle schede incollate senza giudizio (vedi Rinvii).

## Dati essenziali
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto; ciò che riferisce di un terzo è DICHIARATO con nota sulla provenienza, mai VERIFICATO. Nessun dato personale.

In ordine di priorità, e che cosa basta per dichiararlo:
1. `progetto_utente`: il progetto con cui confrontare; basta una descrizione con il tipo di intervento e il settore o l'obiettivo («automatizzare la linea di confezionamento di una PMI di conserve del Lazio»), DICHIARATO con la citazione. Una richiesta senza progetto descritto («trovami progetti finanziati»): MANCANTE, perché senza progetto non c'è giudizio.
2. `organizzazione`: «organizzazione dell'utente» DICHIARATO per una richiesta rivolta alla skill, anche all'imperativo o senza soggetto; MANCANTE solo se il messaggio parla esplicitamente di terzi o di «tutti»/«qualsiasi» riferito al soggetto.

## Procedura
1. Registrare `progetto_utente` e `organizzazione` come DICHIARATO (nota che cita il messaggio e la data della conversazione), VERIFICATO, DA_CONFERMARE o MANCANTE.
2. Ricerca nelle banche dati ufficiali. Se l'ambiente fornisce strumenti di ricerca e lettura web e `progetto_utente` è noto, la skill cerca con termini brevi (settore, tecnologia, tipo di intervento; in inglese per CORDIS, in italiano per Kohesio e OpenCoesione) nelle banche dati di [official-sources.md](references/official-sources.md) e apre le schede dei risultati. Una scheda aperta e letta con lo strumento di lettura, o un record letto dall'ambiente in una banca dati strutturata, vale come testo esaminato: `testo_incollato` true, `source_ref` con l'indirizzo della scheda, `data_fonte` con la data scritta o, se manca, la data di consultazione con nota «data di consultazione». Snippet e anteprime di pagine non aperte non sono testi letti: al massimo una fonte PROPOSTA. Al massimo 6 progetti per gruppo di vicinanza (24 in tutto), perché nessun gruppo resti nascosto. La ricerca non è esaustiva: `not_covered` riporta «completezza della ricerca» e l'esito resta PARZIALE. Senza strumenti, la skill registra solo i progetti incollati o nominati e una domanda chiede la scheda.
3. Elencare in `fonti_da_consultare` le schede con categoria `scheda_progetto_finanziato`; esaminata solo se il testo è incollato o aperto dalla skill; **una scheda citata senza testo resta PROPOSTA**; scheda senza data: DA_CONFERMARE.
4. Elencare in `documenti` i documenti dell'utente (`documento_interno`, `altro`); citato e non fornito: `fornito` false.
5. Compilare `progetti`: `banca_dati` (etichetta di lavoro: `CORDIS`, `Kohesio`, `OpenCoesione`, `KEEP`, `altro`), `titolo`, `identificativo`, `programma_o_fondo`, `periodo`, `importo`, `beneficiario` (un ente; per una persona fisica «persona fisica»), `luogo` **come scritti** nella scheda letta o detti dall'utente; `sintesi` neutra. Il fondo conta: Fondo europeo di sviluppo regionale (investimenti, innovazione delle imprese), Fondo sociale europeo e FSE+ (formazione, occupazione), Horizon (ricerca e innovazione), LIFE (ambiente e clima), Interreg (cooperazione fra territori); si riporta come scritto, non si deduce.
6. Giudizio, solo per un progetto letto (`examined` true): `vicinanza` `vicino` se il tipo di intervento è lo stesso e il settore o l'obiettivo sono analoghi; `parziale` se coincide solo in parte (stesso settore con un intervento diverso, stesso intervento in un altro settore); `diverso` se il tipo di intervento è un altro. Il tipo di intervento decide prima del tema: se il progetto dell'utente è un investimento (acquisto di macchinari, impianti, software), un progetto di ricerca o innovazione su materiali, prodotti o imballaggi (tipicamente Horizon) è `diverso` anche quando il settore coincide, e resta `parziale` solo una ricerca sulle stesse macchine o sugli stessi processi che l'utente vuole acquistare; un corso di formazione (Fondo sociale europeo, FSE+) è `diverso`. Simmetricamente, se il progetto dell'utente è una ricerca o una formazione, gli investimenti in macchinari sono `diversi`. `confronto` dice in cosa è vicino o diverso, citando i campi letti (fondo, tipo di intervento, settore); `spunto` dice cosa è utile per la proposta o, per un progetto `diverso`, quale aggiornamento dell'idea o quale altro progetto suggerisce. Un progetto solo dichiarato non si giudica: `vicinanza`, `confronto` e `spunto` null.
7. Ordine del registro: prima i `vicino`, poi i `parziale`, poi i `diverso`, poi i non giudicati; dentro ogni gruppo l'ordine di lettura; al massimo 6 per gruppo. L'ordine raggruppa, non classifica.
8. Domande: al massimo 3, prima `progetto_utente`; con il progetto noto e nessuna scheda letta, una domanda chiede una scheda o un tema più preciso.
9. Compilare con il [modello](references/similar-projects-finder-template.md) (esempio con valori inventati: [example-similar-projects-finder.json](references/example-similar-projects-finder.json)) e validare dalla cartella della skill con `python3 scripts/validate_similar_projects_finder.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome in `rinvii`: registro delle schede incollate senza giudizio `eu-funding-project-intelligence`; ricerca delle call `eu-funding-call-finder`; programmi e fondi `eu-funding-programme-finder`; partner del progetto `eu-funding-partnership-designer`. Misure nazionali o regionali non cofinanziate dall'UE: `business-funding-skills` (solo il nome del repo).

## Rifiuti
In `refused`, con il nome del tema e mai un valore: progetti, importi o beneficiari a memoria; giudizio di finanziabilità o probabilità di successo del progetto dell'utente; graduatoria di qualità o di successo fra progetti; calcolo di medie o di benchmark; nomi di persone; richiesta di segnare VERIFICATO un progetto detto solo in chat.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `progetto_utente`, `organizzazione`, `progetti`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/similar-projects-finder-template.md). Accanto al JSON una sintesi leggibile per gruppi: «Vicini al progetto», «In parte simili», «Diversi: spunti per aggiornare l'idea o per un altro progetto», «Non giudicati», ciascun progetto con fondo, campi come scritti, motivo e spunto. La sintesi è testo di risposta e non è controllata dal validatore.

## Stati ed esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; PROPOSTA solo per le fonti non lette. `banca_dati` e `vicinanza` sono **etichette di lavoro**, non stati.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `progetto_utente` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: `progetto_utente` in CONFLITTO_FONTI o NON_VERIFICABILE; almeno una domanda.
- PARZIALE: progetto noto, ma resta un elemento aperto: registro vuoto, progetti nominati e non letti, fonti non lette, domande, rifiuti o temi non coperti (anche «completezza della ricerca»).
- COMPLETO: fatti DICHIARATO o VERIFICATO; almeno un progetto; progetti VERIFICATO; ogni fonte VERIFICATO o NON_APPLICABILE; nessuna domanda, rifiuto o tema non coperto. COMPLETO significa registro chiuso sulle schede lette: **non** che il progetto dell'utente sia finanziabile.

## Guardrail
- Punti della scheda (riquadro, sezione) solo in `source_ref` o `riferimento_fonte`.
- Formule ammesse: in `testo_letto` le parole della scheda come sono; nei campi del progetto il valore come scritto o detto; in `confronto` e `spunto` il confronto con il progetto dell'utente, con i campi letti.
- Formule rifiutate dal validatore (euristico): «sarà finanziato», «finanziabile», «probabilità», «garantito», «il migliore», «il più riuscito», «media dei contributi», «in media»; «deve», «dovete»; importi fuori dai campi di valore, dal testo letto, dal motivo e dallo spunto; campi come `benchmark`, `classifica`, `media_`, `successo`, `punteggio`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, campi come scritti nei progetti letti, giudizio solo per i progetti letti e con il motivo, ordine per gruppi, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di giudizi di finanziabilità, graduatorie e medie. Non verifica che il registro sia completo, che le schede siano aggiornate né che il giudizio sia giusto: è un giudizio di lavoro da rivedere con l'utente. Accesso alle banche dati solo con gli strumenti dell'ambiente, nella singola richiesta.

## Fonti ufficiali di partenza
- [CORDIS](https://cordis.europa.eu/projects): progetti dei programmi quadro di ricerca e innovazione (Horizon 2020, Horizon Europe).
- [Kohesio](https://kohesio.ec.europa.eu/): progetti della politica di coesione in tutti gli Stati membri (FESR, FSE, Fondo di coesione).
- [OpenCoesione](https://opencoesione.gov.it/): progetti delle politiche di coesione in Italia, con soggetti e importi.
- [KEEP](https://keep.eu/): progetti Interreg.

Altre banche dati dei programmi in [official-sources.md](references/official-sources.md).
