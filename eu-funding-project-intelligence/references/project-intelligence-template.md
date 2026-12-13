# Modello di scheda di lavoro: registro dei progetti UE già finanziati

La scheda è un file JSON validato con `python3 scripts/validate_project_intelligence.py scheda.json` (dalla cartella della skill: il validatore e la sua copia di `validator_common.py` stanno in `scripts/`). Tutte le chiavi sono obbligatorie; ciò che l'utente non fornisce è `null` (mai «non indicato», «n.d.», «TBD», «da definire», «-»): il rifiuto dei segnaposto vale per il valore intero del campo. Nessun dato personale di persone fisiche: persone per ruolo, enti e partner come organizzazioni. La scheda non aggiunge progetti, importi o partner a memoria, non calcola medie o benchmark e non confronta i progetti per qualità, successo o somiglianza.

Punti del documento: articolo, sezione, paragrafo, tabella o Annex del testo incollato si scrivono solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni niente numeri di articolo né di Annex (nota «letto nella scheda incollata», `riferimento_fonte` «riquadro dei dati del progetto della scheda CORDIS»).

Numeri: in un progetto letto (`examined` true) i numeri di identificativo, periodo, contributo, costo e degli altri campi compaiono nel testo letto (`testo_letto`); in un progetto dichiarato compaiono nella citazione «…» delle parole dell'utente nella nota. La skill non aggiunge cifre a memoria.

## Livello superiore

| Campo | Contenuto |
| --- | --- |
| `scheda_version` | `"1.0"` |
| `request_summary` | Sintesi o citazione della richiesta (qui si può citare la domanda dell'utente così com'è) |
| `outcome`, `outcome_reason` | `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`; motivo (almeno 15 caratteri) se non COMPLETO, altrimenti `null`; il motivo può nominare i temi rifiutati, mai un valore né una formula con cui la scheda promette, consiglia o giudica |
| `perimetro`, `organizzazione` | Fatti essenziali, in quest'ordine di priorità; vedi «Dati essenziali» nella SKILL |
| `progetti` | Registro, vedi sotto |
| `documenti`, `fonti_da_consultare`, `questions` | Elenchi, vedi sotto |
| `rinvii`, `not_covered`, `refused` | Elenchi (anche vuoti) |

## Fatto
`value`, `status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI.
- DICHIARATO: `examined` false, `data_fonte` null, nota che cita il messaggio e la data della conversazione («dichiarato nel messaggio dell'utente del 2026-12-12»). Le parole dell'utente si citano tra «…», attribuite a lui; dentro la citazione durate e importi come detti sono ammessi, fuori no. Un fatto riferito da un terzo («il Project Officer ci ha detto») è DICHIARATO con nota sulla provenienza, mai VERIFICATO.
- Soggetto della richiesta (`organizzazione` o `beneficiario`, se la scheda lo registra): «organizzazione dell'utente» DICHIARATO anche per una richiesta rivolta alla skill all'imperativo o senza soggetto («fammi…», «dimmi…», «calcolami…», «controllami…»); MANCANTE solo se il messaggio parla esplicitamente di terzi o di «tutti»/«qualsiasi». Il validatore rifiuta il soggetto MANCANTE quando `request_summary` cita il messaggio tra «…» (o lo riassume in prima persona o all'imperativo) senza terzi né «tutti»/«qualsiasi».
- Dichiarazioni di terzi: DICHIARATO, mai VERIFICATO, con la provenienza nella nota e le parole citate tra «…», nella voce in cui starebbe se lo dicesse l'utente. Un valore che la scheda non ospita (margine o residuo, giudizio, punteggio non da autovalutazione né da ESR) va in `refused` con il nome del tema e la provenienza, senza il valore (il validatore rifiuta un rifiuto che riporta il numero riferito). Una regola o un obbligo riferiti da un terzo non stanno fra quelli letti: voce DICHIARATO con nota sulla provenienza, oppure il solo `refused`.
- Perimetro: `perimetro` si apre con la voce minima (DICHIARATO con le parole dell'utente, anche senza nome) quando il messaggio porta un contenuto (un fatto, un testo incollato, una call o un programma nominati, una parte descritta); resta MANCANTE solo per una domanda di soli pareri senza alcun contenuto.
- VERIFICATO: `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio). Per le voci `source_ref` indica il punto della scheda (riquadro, sezione), non il solo titolo.
- Documento esaminato senza data: `data_fonte` null, al massimo DA_CONFERMARE (o NON_VERIFICABILE) con nota.
- MANCANTE: `value` null. DA_CONFERMARE, NON_VERIFICABILE: `value` null e nota.
- CONFLITTO_FONTI: `value` null, nota, `fonti` con almeno due voci `{source_ref, examined: true, data_fonte, riportato}` distinte; `data_fonte` della voce null. `fonti` è `[]` negli altri stati.
- Voce in CONFLITTO_FONTI (forma unica): restano compilati i campi che identificano la voce (nome, descrizione, titolo, codice, tipo); vanno a null solo i campi di valore che divergono fra i due testi (almeno uno); `examined` true, `testo_letto` null, `source_ref` (e `riferimento_fonte`, se compilato) che nomina entrambi i punti, `data_fonte` null; i due testi in `fonti` e fra le fonti o i documenti della scheda, dove restano ciascuno VERIFICATO con la sua data, anche se della stessa categoria (bando e rettifica, topic e corrigendum: due voci di `fonti_da_consultare`). Una fonte di `fonti_da_consultare` non è mai CONFLITTO_FONTI: il conflitto si registra sulla voce. Un testo successivo che diverge resta CONFLITTO_FONTI anche se più recente: la skill non decide quale testo prevale, e una domanda chiede quale fa fede.
- Voce NON_APPLICABILE (per dichiarazione dell'utente, mai dedotta): lo stato lo dà la dichiarazione, con nota che cita il messaggio; una voce letta nel testo incollato resta `examined` true con `source_ref`, `data_fonte`, `testo_letto` e `riferimento_fonte`; vanno a null i soli campi di valore (quelli che con CONFLITTO_FONTI vanno a null se divergono), mentre i campi che identificano la voce (nome, descrizione, titolo, codice, tipo) restano compilati.
- Voce NON_APPLICABILE per dichiarazione dell'utente: nota che cita il messaggio; se la voce è stata letta nel testo incollato, `examined` true con testo e punto letti; valori null.

## `progetti[]`
`id`, `titolo_o_acronimo`, `identificativo`, `programma`, `periodo`, `contributo_ue`, `costo_totale`, `partecipanti`, `sintesi`, `testo_letto`, `riferimento_fonte`, `fonti_ids`, `documenti_ids`, più i campi di stato e fonte (`status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`; una voce di registro non ha `value`).
- `titolo_o_acronimo` obbligatorio; gli altri campi come scritti nella scheda o detti dall'utente, `null` se assenti (mai zero per un importo che manca, mai un valore completato a memoria). `partecipanti`: organizzazioni come scritte, senza persone. `sintesi` neutra.
- Letto: nella scheda incollata (`fonti_ids` con una fonte `scheda_progetto_finanziato` esaminata) o nell'elenco esportato fornito (`documenti_ids` con un documento `elenco_esportato` fornito); i numeri dei campi compaiono nel testo letto.
- Dichiarato: nota con le parole dell'utente tra «…» (fonte: il messaggio e la sua data); i numeri dei campi compaiono nella citazione; resta aperto finché non si legge la scheda.
- Stati: VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI (null solo i campi che divergono, ciò che ciascuna scheda riporta in `fonti`), NON_APPLICABILE. Mai MANCANTE né PROPOSTA.

## `documenti[]`
`id`, `categoria` (`elenco_esportato`, `documento_interno`, `altro`), `descrizione` (del documento, non il contenuto), `fornito`, più i campi di stato e fonte (`status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`; una voce di registro non ha `value`). Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE.
- Citato e non fornito: `fornito` false, `examined` false, di solito DICHIARATO, mai VERIFICATO; una domanda può chiederne il testo.
- Fornito solo se il testo è nella conversazione: «ti mando», «te la giro», «ti allego», «ce l'ho» senza il testo incollato = citato e non fornito (`fornito` false), anche se il messaggio lo dà per inviato.
- Fornito: `examined` true; VERIFICATO con data completa, altrimenti DA_CONFERMARE o NON_VERIFICABILE con nota.

## `fonti_da_consultare[]`
Categorie: `scheda_progetto_finanziato` (una voce per scheda), `call_o_topic`, tutte elencate anche nella scheda bloccata. Campi: `id`, `categoria`, `descrizione` (senza contenuti a memoria), `testo_incollato`, `riferimento_fonte`, più i campi di stato e fonte (`status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`; una voce di registro non ha `value`). Stati: PROPOSTA, VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, NON_APPLICABILE (mai CONFLITTO_FONTI: il conflitto si registra sulla voce).
- Testo non incollato (anche se scaricato dal portale, ricevuto o consultato): `testo_incollato` false, `examined` false, PROPOSTA (o NON_APPLICABILE con nota che cita il messaggio dell'utente), `riferimento_fonte` null. Nella nota di una fonte NON_APPLICABILE le parole dell'utente stanno tra «…», attribuite al messaggio («l'utente dichiara nel messaggio: «siamo beneficiario unico, non c'è consortium agreement»»): la citazione non è una formula della skill.
- Fase o atto dichiarati: se l'utente dichiara la fase (proposta in preparazione o in valutazione, bozza della proposta, call non ancora pubblicata) o che l'atto non esiste o non lo riguarda, la fonte che in quella fase non può esistere (Grant Agreement firmato, suoi allegati, amendment durante la proposta) o l'atto dichiarato inesistente è NON_APPLICABILE con nota che cita il messaggio; senza dichiarazione resta PROPOSTA. Un testo che in quella fase esiste già (modello, topic, guida) non è NON_APPLICABILE per la sola fase. Un documento annunciato («la scriveremo», «potrebbe arrivare», «te lo incollo dopo») resta PROPOSTA: la nota di una fonte NON_APPLICABILE non annuncia il testo.
- Testo incollato: `testo_incollato` true, `examined` true, `source_ref`, `data_fonte`; VERIFICATO con `riferimento_fonte`; senza data DA_CONFERMARE con nota. Una fonte incollata senza data (DA_CONFERMARE) porta comunque `riferimento_fonte` se se ne legge un punto: è il punto del testo letto, non una citazione a memoria; una fonte non incollata lo ha `null`.

## Domande, rinvii, rifiuti
- `questions[]`: `id`, `text` (un solo punto interrogativo), `resolves`. Al massimo 3; almeno min(3, essenziali aperti); prima le domande sugli essenziali aperti in ordine `perimetro`, `organizzazione`. `resolves`: nome di un fatto o id di una voce aperta; id di un documento citato e non fornito; id di una fonte PROPOSTA; nome di un registro vuoto (`progetti`); id di una voce DICHIARATO solo se la domanda ne chiede il testo o il documento (incollare, allegare, fornire, condividere, inviare); mai una casella PROPOSTA, una voce chiusa da un testo letto o un id inesistente. Domande di perimetro con «deve» e un verbo di ambito (tenere, essere tenuto, coprire, riguardare, includere, preparare, elencare, contenere) sono ammesse: chiedono un dato, non affermano un obbligo («Per quale organizzazione deve essere tenuto il registro?»).
- `rinvii[]`: `skill` (un'altra skill del repo, oppure `business-funding-skills`), `motivo` (solo testo, niente link né percorsi). `not_covered[]`: `topic`, `reason`. `refused[]`: `request`, `reason` (può nominare il tema rifiutato, anche in elenco: «calcolo di medie o di benchmark», «confronto di qualità fra progetti», «garanzia di esito»; mai un valore né una formula con cui la scheda promette, consiglia o giudica).

## Esito
BLOCCATO_DA_DATI con un essenziale MANCANTE o DA_CONFERMARE; BLOCCATO_DA_FONTI con un essenziale in CONFLITTO_FONTI o NON_VERIFICABILE; in entrambi almeno una domanda. Altrimenti PARZIALE se resta un elemento aperto (nessun progetto, progetto non chiuso, documento non esaminato, scheda non incollata, domanda, rifiuto, tema non coperto), COMPLETO se nessuno, con almeno una scheda VERIFICATO. Con i dati essenziali noti e nessun testo incollato, una domanda chiede una scheda. COMPLETO non dice che il registro comprenda tutti i progetti del tema.

## Cosa la scheda non contiene
Nessun progetto, importo o partner a memoria, nessun benchmark, media o confronto di qualità, nessun fattore di successo, nessun giudizio di somiglianza, nessun punteggio, probabilità o garanzia, nessun dato personale. Il validatore rifiuta campi come `benchmark`, `confronto`, `qualita`, `successo`, `similarita`, `media_`, `classifica`, `lezioni`, `esito` e, in modo euristico, le formule.

Esempio completo con valori inventati: [`example-project-intelligence.json`](example-project-intelligence.json).
