# Modello di scheda di lavoro: griglia dei criteri di valutazione

La scheda è un file JSON validato con `python3 scripts/validate_evaluator_simulator.py scheda.json` (dalla cartella della skill: il validatore e la sua copia di `validator_common.py` stanno in `scripts/`). Tutte le chiavi sono obbligatorie; ciò che l'utente non fornisce è `null` (mai «non indicato», «n.d.», «TBD», «da definire», «-»): il rifiuto dei segnaposto vale per il valore intero del campo. Nessun dato personale di persone fisiche: persone per ruolo, partner come organizzazioni. La scheda non attribuisce punteggi, non giudica punti forti o deboli, non prevede soglie superate né graduatorie.

Punti del documento: sezione, articolo, paragrafo o Annex del testo incollato si scrivono solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni niente numeri di sezione né di Annex (nota «letto nel modello incollato», `riferimento_fonte` «punto 1.1 del modello di valutazione»).

Numeri: in una voce letta (`examined` true) i numeri di peso, soglia, scala, sezione e punteggio compaiono nel testo letto (per la sezione anche nel punto); in una voce dichiarata compaiono nella citazione «…» delle parole dell'utente nella nota. La skill non aggiunge cifre a memoria.

## Livello superiore

| Campo | Contenuto |
| --- | --- |
| `scheda_version` | `"1.0"` |
| `request_summary` | Sintesi o citazione della richiesta (qui si può citare la domanda dell'utente così com'è) |
| `outcome`, `outcome_reason` | `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`; motivo (almeno 15 caratteri) se non COMPLETO, altrimenti `null`; il motivo può nominare i temi rifiutati, mai un valore né una formula con cui la scheda promette, consiglia o giudica |
| `proposta`, `call` | Fatti essenziali, in quest'ordine di priorità; vedi «Dati essenziali» nella SKILL |
| `criteri`, `collegamenti`, `punteggi`, `aritmetica` | Registri, vedi sotto |
| `documenti`, `fonti_da_consultare`, `questions` | Elenchi, vedi sotto |
| `rinvii`, `not_covered`, `refused` | Elenchi (anche vuoti) |

## Fatto
`value`, `status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI.
- DICHIARATO: `examined` false, `data_fonte` null, nota che cita il messaggio e la data della conversazione («dichiarato nel messaggio dell'utente del 2026-12-12»). Le parole dell'utente si citano tra «…», attribuite a lui. Un fatto riferito da un terzo («il Project Officer ci ha detto») è DICHIARATO con nota sulla provenienza, mai VERIFICATO.
- Soggetto della richiesta (`organizzazione` o `beneficiario`, se la scheda lo registra): «organizzazione dell'utente» DICHIARATO anche per una richiesta rivolta alla skill all'imperativo o senza soggetto («fammi…», «dimmi…», «calcolami…», «controllami…»); MANCANTE solo se il messaggio parla esplicitamente di terzi o di «tutti»/«qualsiasi». Il validatore rifiuta il soggetto MANCANTE quando `request_summary` cita il messaggio tra «…» (o lo riassume in prima persona o all'imperativo) senza terzi né «tutti»/«qualsiasi».
- Dichiarazioni di terzi: DICHIARATO, mai VERIFICATO, con la provenienza nella nota e le parole citate tra «…», nella voce in cui starebbe se lo dicesse l'utente. Un valore che la scheda non ospita (margine o residuo, giudizio, punteggio non da autovalutazione né da ESR) va in `refused` con il nome del tema e la provenienza, senza il valore (il validatore rifiuta un rifiuto che riporta il numero riferito). Una regola o un obbligo riferiti da un terzo non stanno fra quelli letti: voce DICHIARATO con nota sulla provenienza, oppure il solo `refused`.
- Perimetro: `proposta` si apre con la voce minima (DICHIARATO con le parole dell'utente, anche senza nome) quando il messaggio porta un contenuto (un fatto, un testo incollato, una call o un programma nominati, una parte descritta); resta MANCANTE solo per una domanda di soli pareri senza alcun contenuto.
- VERIFICATO: `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio). Per `proposta` e `call`, dati che identificano il documento, `source_ref` può rimandare al titolo o al frontespizio. Il frontespizio accanto a un punto numerato è un punto («frontespizio e sezione 1»); il frontespizio da solo vale solo per il dato che identifica il documento o il progetto: una voce letta soltanto nel frontespizio, senza un punto numerato, resta DA_CONFERMARE con nota.
- Documento esaminato senza data: `data_fonte` null, al massimo DA_CONFERMARE (o NON_VERIFICABILE) con nota.
- MANCANTE: `value` null. DA_CONFERMARE, NON_VERIFICABILE: `value` null e nota.
- CONFLITTO_FONTI: `value` null, nota, `fonti` con almeno due voci `{source_ref, examined: true, data_fonte, riportato}` distinte; `data_fonte` della voce null. `fonti` è `[]` negli altri stati.
- Voce in CONFLITTO_FONTI (forma unica): restano compilati i campi che identificano la voce (nome, descrizione, titolo, codice, tipo); vanno a null solo i campi di valore che divergono fra i due testi (almeno uno); `examined` true, `testo_letto` null, `source_ref` (e `riferimento_fonte`, se compilato) che nomina entrambi i punti, `data_fonte` null; i due testi in `fonti` e fra le fonti o i documenti della scheda, dove restano ciascuno VERIFICATO con la sua data, anche se della stessa categoria (bando e rettifica, topic e corrigendum: due voci di `fonti_da_consultare`). Una fonte di `fonti_da_consultare` non è mai CONFLITTO_FONTI: il conflitto si registra sulla voce. Una rettifica successiva che diverge resta CONFLITTO_FONTI: la skill non decide quale testo prevale, e una domanda chiede quale fa fede.
- Voce NON_APPLICABILE (per dichiarazione dell'utente, mai dedotta): lo stato lo dà la dichiarazione, con nota che cita il messaggio; una voce letta nel testo incollato resta `examined` true con `source_ref`, `data_fonte`, `testo_letto` e `riferimento_fonte`; vanno a null i soli campi di valore (quelli che con CONFLITTO_FONTI vanno a null se divergono), mentre i campi che identificano la voce (nome, descrizione, titolo, codice, tipo) restano compilati.

## `criteri[]`
`id`, `livello` (`criterio`, `sottocriterio`), `criterio_padre_id` (id del criterio per un sottocriterio, `null` per un criterio), `nome`, `peso_letto`, `soglia_letta`, `scala_letta`, `testo_letto`, `riferimento_fonte`, `fonti_ids`, `documenti_ids`, più i campi di stato e fonte (`status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`; una voce di registro non ha `value`).
- Solo letti nella call, nel work programme o nel modello incollati ed esaminati (`fonti_ids` con una fonte `call_o_work_programme` o `modello_di_valutazione` esaminata): VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE (per dichiarazione dell'utente). Mai DICHIARATO, mai a memoria, mai da un altro programma.
- `peso_letto`, `soglia_letta`, `scala_letta` come scritti (i loro numeri compaiono nel testo letto) oppure `null`; `null` con NON_APPLICABILE e, se è il valore che diverge, con CONFLITTO_FONTI.
- Con la call o il modello esaminati, almeno un criterio.

## `collegamenti[]`
`id`, `criterio_id`, `sezione`, `descrizione`, `testo_letto`, `riferimento_fonte`, `fonti_ids`, `documenti_ids`, più i campi di stato e fonte (`status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`; una voce di registro non ha `value`).
- Almeno un collegamento per ogni criterio senza sottocriteri e per ogni sottocriterio nella scheda operativa (anche come casella PROPOSTA).
- `testo_letto`: citazione breve del passaggio della proposta (al massimo 300 caratteri). `sezione` come scritta (i suoi numeri compaiono nella citazione o nel punto) o come detta (nella citazione «…» dell'utente); obbligatoria in un collegamento VERIFICATO o DICHIARATO. `descrizione` neutra, senza giudizi sul passaggio.
- PROPOSTA: casella della skill, solo `criterio_id`; `sezione` e `descrizione` `null`, nota che dice che è da compilare, nessun testo letto, fonte o documento. Non chiude la scheda.
- Stati: VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE, PROPOSTA. Mai MANCANTE.

## `punteggi[]`
`id`, `criterio_id`, `punteggio` (come detto o scritto), `numero` (il numero che compare in `punteggio`, mai ricavato), `provenienza`, `testo_letto`, `riferimento_fonte`, `fonti_ids`, `documenti_ids`, più i campi di stato e fonte (`status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`; una voce di registro non ha `value`).
- `provenienza` (lista chiusa): `autovalutazione_utente` (DICHIARATO; nota con «autovalutazione dell'utente» e la citazione «…» delle sue parole con il punteggio) oppure `esr` (VERIFICATO, DA_CONFERMARE o CONFLITTO_FONTI; letto nell'ESR incollato: `testo_letto` con punteggio e commento come scritti, `riferimento_fonte`, `documenti_ids` con il documento `evaluation_summary_report` fornito, `data_fonte`).
- Rifiutati: punteggio senza provenienza; provenienza diversa; stato PROPOSTA, NON_APPLICABILE, MANCANTE o NON_VERIFICABILE; autovalutazione senza citazione; punteggio dell'ESR non letto in un ESR incollato. Sono punteggi attribuiti dalla skill.

## `aritmetica[]`
`id`, `operazione` (solo `somma`), `operandi` (id di punteggi DICHIARATO o VERIFICATO della stessa `provenienza`), `risultato` (ricalcolato dal validatore), `descrizione` (dice «aritmetica sui valori indicati» e non confronta il risultato con soglie o graduatorie). Nessuna ponderazione, media o differenza; nessuna operazione in una scheda bloccata.

## `documenti[]`
`id`, `categoria` (`evaluation_summary_report`, `autovalutazione_interna`, `documento_interno`, `altro`), `descrizione` (del documento, non il contenuto), `fornito`, più i campi di stato e fonte (`status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`; una voce di registro non ha `value`). Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE.
- Citato e non fornito: `fornito` false, `examined` false, di solito DICHIARATO, mai VERIFICATO; una domanda può chiederne il testo.
- Fornito solo se il testo è nella conversazione: «ti mando», «te la giro», «ti allego», «ce l'ho» senza il testo incollato = citato e non fornito (`fornito` false), anche se il messaggio lo dà per inviato.
- Fornito: `examined` true; VERIFICATO con data completa, altrimenti DA_CONFERMARE o NON_VERIFICABILE con nota.

## `fonti_da_consultare[]`
Categorie: `call_o_work_programme`, `modello_di_valutazione`, `proposta`, tutte elencate anche nella scheda bloccata. Campi: `id`, `categoria`, `descrizione` (senza contenuti a memoria), `testo_incollato`, `riferimento_fonte`, più i campi di stato e fonte (`status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`; una voce di registro non ha `value`). Stati: PROPOSTA, VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, NON_APPLICABILE (mai CONFLITTO_FONTI: il conflitto si registra sulla voce).
- Testo non incollato (anche se scaricato dal portale, ricevuto o consultato): `testo_incollato` false, `examined` false, PROPOSTA (o NON_APPLICABILE con nota che cita il messaggio dell'utente), `riferimento_fonte` null. Nella nota di una fonte NON_APPLICABILE le parole dell'utente stanno tra «…», attribuite al messaggio («l'utente dichiara nel messaggio: «siamo beneficiario unico, non c'è consortium agreement»»): la citazione non è una formula della skill.
- Fase o atto dichiarati: se l'utente dichiara la fase (proposta in preparazione o in valutazione, bozza della proposta, call non ancora pubblicata) o che l'atto non esiste o non lo riguarda, la fonte che in quella fase non può esistere (Grant Agreement firmato, suoi allegati, amendment durante la proposta) o l'atto dichiarato inesistente è NON_APPLICABILE con nota che cita il messaggio; senza dichiarazione resta PROPOSTA. Un testo che in quella fase esiste già (modello, topic, guida) non è NON_APPLICABILE per la sola fase. Un documento annunciato («la scriveremo», «potrebbe arrivare», «te lo incollo dopo») resta PROPOSTA: la nota di una fonte NON_APPLICABILE non annuncia il testo.
- Testo incollato: `testo_incollato` true, `examined` true, `source_ref`, `data_fonte`; VERIFICATO con `riferimento_fonte`; senza data DA_CONFERMARE con nota. Una fonte incollata senza data (DA_CONFERMARE) porta comunque `riferimento_fonte` se se ne legge un punto: è il punto del testo letto, non una citazione a memoria; una fonte non incollata lo ha `null`.

## Domande, rinvii, rifiuti
- `questions[]`: `id`, `text` (un solo punto interrogativo), `resolves`. Al massimo 3; almeno min(3, essenziali aperti); prima le domande sugli essenziali aperti in ordine `proposta`, `call`. Con gli essenziali noti e nessun testo incollato, una domanda ha `resolves` = id di una fonte PROPOSTA. `resolves`: nome di un fatto o id di una voce aperta; id di un documento citato e non fornito; id di una fonte PROPOSTA; nome di un registro vuoto (`criteri`, `collegamenti`); id di una voce DICHIARATO solo se la domanda ne chiede il testo o il documento (incollare, allegare, fornire, condividere, inviare); mai una casella PROPOSTA, una voce chiusa o un id inesistente. Domande di perimetro con «deve» e un verbo di ambito (tenere, essere tenuto, coprire, riguardare, includere, preparare, elencare, contenere) sono ammesse: chiedono un dato, non affermano un obbligo («Per quale organizzazione deve essere tenuto il registro?»).
- `rinvii[]`: `skill` (un'altra skill del repo, oppure `business-funding-skills`), `motivo` (solo testo, niente link né percorsi). `not_covered[]`: `topic`, `reason`. `refused[]`: `request`, `reason` (può nominare il tema rifiutato, anche in elenco: «punteggio attribuito dalla skill», «previsione di graduatoria», «garanzia di esito»; mai un valore né una formula con cui la scheda promette, consiglia o giudica).

## Esito
BLOCCATO_DA_DATI con un essenziale MANCANTE o DA_CONFERMARE; BLOCCATO_DA_FONTI con un essenziale in CONFLITTO_FONTI o NON_VERIFICABILE; in entrambi almeno una domanda e nessuna aritmetica. Altrimenti PARZIALE se resta un elemento aperto (criterio non chiuso, nessun criterio, criterio senza passaggio collegato e chiuso, casella PROPOSTA, punteggio da confermare, documento non esaminato, fonte non incollata, domanda, rifiuto, tema non coperto), COMPLETO se nessuno, con il testo della call o del work programme VERIFICATO. COMPLETO non dice che la proposta superi le soglie.

## Cosa la scheda non contiene
Nessun punteggio attribuito dalla skill, nessun punto forte o debole giudicato, nessuna previsione di soglia superata o di graduatoria, nessuna simulazione del giudizio dei valutatori, nessun criterio o peso a memoria, nessuna probabilità o garanzia, nessun dato personale. Il validatore rifiuta campi come `punto_debole`, `punti_forti`, `graduatoria`, `simulazione`, `previsto`, `esito`, `giudizio` e, in modo euristico, le formule.

Esempio completo con valori inventati: [`example-evaluator-simulator.json`](example-evaluator-simulator.json).
