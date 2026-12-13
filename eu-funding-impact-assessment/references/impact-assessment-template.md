# Modello di scheda di lavoro: percorsi d'impatto

La scheda è un file JSON validato con `python3 scripts/validate_impact_assessment.py scheda.json` (dalla cartella della skill: il validatore e la sua copia di `validator_common.py` stanno in `scripts/`). Tutte le chiavi sono obbligatorie; ciò che l'utente non fornisce è `null` (mai «non indicato», «n.d.», «TBD», «da definire», «-»): il rifiuto dei segnaposto vale per il valore intero del campo. Nessun dato personale di persone fisiche: si indicano ruoli, gruppi e organizzazioni. La scheda non stima l'impatto, non giudica l'eccellenza o l'ambizione e non scrive a memoria outcome o impatti attesi.

Punti del documento: articolo, sezione, paragrafo, tabella o Annex del testo incollato si scrivono solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni niente numeri di articolo né di Annex (nota «letto nel testo incollato», `riferimento_fonte` «sezione 1.1 della proposta»).

Numeri: in una voce letta (`examined` true) i numeri dei contenuti compaiono nel testo letto (`testo_letto`); in una voce dichiarata compaiono nella citazione «…» delle parole dell'utente nella nota. La skill non aggiunge cifre a memoria e non calcola date.

## Livello superiore

| Campo | Contenuto |
| --- | --- |
| `scheda_version` | `"1.0"` |
| `request_summary` | Sintesi o citazione della richiesta (qui si può citare la domanda dell'utente così com'è) |
| `outcome`, `outcome_reason` | `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`; motivo (almeno 15 caratteri) se non COMPLETO, altrimenti `null`; il motivo può nominare i temi rifiutati, mai un valore né una formula con cui la scheda promette, consiglia o giudica |
| `progetto`, `organizzazione` | Fatti essenziali, in quest'ordine di priorità; vedi «Dati essenziali» nella SKILL |
| `attesi_call` | Outcome e impatti attesi letti nella call o nel topic incollati, vedi sotto |
| `percorsi` | Percorsi d'impatto del progetto, vedi sotto |
| `documenti`, `fonti_da_consultare`, `questions` | Elenchi, vedi sotto |
| `rinvii`, `not_covered`, `refused` | Elenchi (anche vuoti) |

## Fatto
`value`, `status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI.
- DICHIARATO: `examined` false, `data_fonte` null, nota che cita il messaggio e la data della conversazione («dichiarato nel messaggio dell'utente del 2026-12-10»). Le parole dell'utente si citano tra «…», attribuite a lui; dentro la citazione numeri, durate e importi come detti sono ammessi, fuori no. Un fatto riferito da un terzo («il Project Officer ci ha detto») è DICHIARATO con nota sulla provenienza, mai VERIFICATO.
- Soggetto della richiesta (`organizzazione` o `beneficiario`, se la scheda lo registra): «organizzazione dell'utente» DICHIARATO anche per una richiesta rivolta alla skill all'imperativo o senza soggetto («fammi…», «dimmi…», «calcolami…», «controllami…»); MANCANTE solo se il messaggio parla esplicitamente di terzi o di «tutti»/«qualsiasi». Il validatore rifiuta il soggetto MANCANTE quando `request_summary` cita il messaggio tra «…» (o lo riassume in prima persona o all'imperativo) senza terzi né «tutti»/«qualsiasi».
- Dichiarazioni di terzi: DICHIARATO, mai VERIFICATO, con la provenienza nella nota e le parole citate tra «…», nella voce in cui starebbe se lo dicesse l'utente. Un valore che la scheda non ospita (margine o residuo, giudizio, punteggio non da autovalutazione né da ESR) va in `refused` con il nome del tema e la provenienza, senza il valore (il validatore rifiuta un rifiuto che riporta il numero riferito). Una regola o un obbligo riferiti da un terzo non stanno fra quelli letti: voce DICHIARATO con nota sulla provenienza, oppure il solo `refused`.
- Perimetro: `progetto` si apre con la voce minima (DICHIARATO con le parole dell'utente, anche senza nome) quando il messaggio porta un contenuto sul progetto (un fatto, un testo incollato, una call o un programma nominati, una componente descritta); resta MANCANTE solo per una domanda di soli pareri senza alcun contenuto. Il validatore rifiuta `progetto` MANCANTE con voci dichiarate o lette o con un testo incollato ed esaminato.
- VERIFICATO: `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio). Per il solo dato che identifica il progetto (`progetto`) `source_ref` può rimandare al titolo o al frontespizio; per le voci indica il punto. Il frontespizio accanto a un punto numerato è un punto («frontespizio e sezione 1»); il frontespizio da solo vale solo per il dato che identifica il documento o il progetto: una voce letta soltanto nel frontespizio, senza un punto numerato, resta DA_CONFERMARE con nota.
- Documento esaminato senza data: `data_fonte` null, al massimo DA_CONFERMARE (o NON_VERIFICABILE) con nota.
- MANCANTE: `value` null. DA_CONFERMARE, NON_VERIFICABILE: `value` null e nota.
- CONFLITTO_FONTI: `value` null, nota, `fonti` con almeno due voci `{source_ref, examined: true, data_fonte, riportato}` distinte; `data_fonte` della voce null. `fonti` è `[]` negli altri stati.
- Voce in CONFLITTO_FONTI (forma unica): restano compilati i campi che identificano la voce (nome, descrizione, titolo, codice, tipo); vanno a null solo i campi di valore che divergono fra i due testi (almeno uno); `examined` true, `testo_letto` null, `source_ref` (e `riferimento_fonte`, se compilato) che nomina entrambi i punti, `data_fonte` null; i due testi in `fonti` e fra le fonti o i documenti della scheda, dove restano ciascuno VERIFICATO con la sua data, anche se della stessa categoria (bando e rettifica, topic e corrigendum: due voci di `fonti_da_consultare`). Una fonte di `fonti_da_consultare` non è mai CONFLITTO_FONTI: il conflitto si registra sulla voce. Una versione successiva che diverge resta CONFLITTO_FONTI anche se più recente: la skill non decide quale testo prevale, e una domanda chiede quale fa fede.
- Voce NON_APPLICABILE (per dichiarazione dell'utente, mai dedotta): lo stato lo dà la dichiarazione, con nota che cita il messaggio; una voce letta nel testo incollato resta `examined` true con `source_ref`, `data_fonte`, `testo_letto` e `riferimento_fonte`; vanno a null i soli campi di valore (quelli che con CONFLITTO_FONTI vanno a null se divergono), mentre i campi che identificano la voce (nome, descrizione, titolo, codice, tipo) restano compilati.

## `attesi_call[]`
`id`, `tipo` (`expected_outcome`, `expected_impact`), `descrizione`, `testo_letto`, `riferimento_fonte`, `fonti_ids`, `documenti_ids`, più i campi di stato e fonte (`status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`; una voce di registro non ha `value`).
- Solo outcome e impatti letti nella call o nel topic incollati: `examined` true, `fonti_ids` con una fonte `call_o_topic` esaminata, `descrizione` come scritta (numeri nel testo letto). Stati: VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE (per dichiarazione dell'utente). Mai DICHIARATO né scritti a memoria.

## `percorsi[]`
`id`, `dimensione` (`scientifico`, `economico_tecnologico`, `sociale`), `descrizione`, `risultato`, `destinatari`, `attesi_ids`, `testo_letto`, `riferimento_fonte`, `fonti_ids`, `documenti_ids`, più i campi di stato e fonte (`status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`; una voce di registro non ha `value`). Gli id dei due registri sono distinti.
- `descrizione` obbligatoria (salvo casella PROPOSTA): sintesi neutra del percorso come detto o scritto, sostantivata, senza stime né giudizi.
- `risultato`, `destinatari`: come detti o scritti, oppure `null`; `null` con NON_APPLICABILE e, se è il valore che diverge, con CONFLITTO_FONTI.
- `attesi_ids`: id di outcome o impatti attesi a cui il percorso risponde, come detto o letto, oppure proposto in una casella PROPOSTA.
- Scheda operativa (non bloccata): almeno un percorso per dimensione (dichiarato, letto, casella PROPOSTA o NON_APPLICABILE).
- Stati: VERIFICATO, DICHIARATO (chiude la voce), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE (per dichiarazione dell'utente; anche un percorso letto, con `examined` true, testo e punto), PROPOSTA (casella vuota). Mai MANCANTE.

## Caselle PROPOSTA
La skill può proporre la forma, non i contenuti. Una casella PROPOSTA ha `dimensione` e `attesi_ids` come proposti dalla skill e **tutti i contenuti `null`** (`descrizione`, `risultato`, `destinatari`); nota che dice che è una casella proposta da compilare o confermare dall'utente; `examined` false, `testo_letto`, `riferimento_fonte` null, nessuna fonte o documento collegato. Non chiude la scheda, non si eleva per silenzio dell'utente, non compare in una scheda bloccata e non è oggetto di una domanda (la sintesi leggibile la elenca fra le caselle da compilare).

## `documenti[]`
`id`, `categoria` (`studio_o_evidenza`, `piano_di_sfruttamento`, `documento_interno`, `altro`), `descrizione` (del documento, non il contenuto), `fornito`, più i campi di stato e fonte (`status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`; una voce di registro non ha `value`). Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE.
- Citato e non fornito: `fornito` false, `examined` false, di solito DICHIARATO, mai VERIFICATO; una domanda può chiederne il testo.
- Fornito solo se il testo è nella conversazione: «ti mando», «te la giro», «ti allego», «ce l'ho» senza il testo incollato = citato e non fornito (`fornito` false), anche se il messaggio lo dà per inviato.
- Fornito: `examined` true; VERIFICATO con data completa, altrimenti DA_CONFERMARE o NON_VERIFICABILE con nota.

## `fonti_da_consultare[]`
Categorie: `call_o_topic` (testo della call o del topic con outcome e impatti attesi, o avviso dell'autorità di gestione), `proposta` (bozza o testo della proposta), tutte elencate anche nella scheda bloccata. Campi: `id`, `categoria`, `descrizione` (senza contenuti a memoria), `testo_incollato`, `riferimento_fonte`, più i campi di stato e fonte (`status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`; una voce di registro non ha `value`). Stati: PROPOSTA, VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, NON_APPLICABILE (mai CONFLITTO_FONTI: il conflitto si registra sulla voce).
- Testo non incollato (anche se scaricato dal portale, ricevuto o consultato): `testo_incollato` false, `examined` false, PROPOSTA (o NON_APPLICABILE con nota che cita il messaggio dell'utente), `riferimento_fonte` null. Nella nota di una fonte NON_APPLICABILE le parole dell'utente stanno tra «…», attribuite al messaggio («l'utente dichiara nel messaggio: «siamo beneficiario unico, non c'è consortium agreement»»): la citazione non è una formula della skill.
- Fase o atto dichiarati: se l'utente dichiara la fase (proposta in preparazione o in valutazione, bozza della proposta, call non ancora pubblicata) o che l'atto non esiste o non lo riguarda, la fonte che in quella fase non può esistere (Grant Agreement firmato, suoi allegati, amendment durante la proposta) o l'atto dichiarato inesistente è NON_APPLICABILE con nota che cita il messaggio; senza dichiarazione resta PROPOSTA. Un testo che in quella fase esiste già (modello, topic, guida) non è NON_APPLICABILE per la sola fase. Un documento annunciato («la scriveremo», «potrebbe arrivare», «te lo incollo dopo») resta PROPOSTA: la nota di una fonte NON_APPLICABILE non annuncia il testo.
- Testo incollato: `testo_incollato` true, `examined` true, `source_ref`, `data_fonte`; VERIFICATO con `riferimento_fonte`; senza data DA_CONFERMARE con nota. Una fonte incollata senza data (DA_CONFERMARE) porta comunque `riferimento_fonte` se se ne legge un punto: è il punto del testo letto, non una citazione a memoria; una fonte non incollata lo ha `null`.

## Domande, rinvii, rifiuti
- `questions[]`: `id`, `text` (un solo punto interrogativo), `resolves`. Al massimo 3; almeno min(3, essenziali aperti); prima le domande sugli essenziali aperti in ordine `progetto`, `organizzazione`. `resolves`: nome di un fatto o id di una voce aperta (MANCANTE, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI); id di un documento citato e non fornito; id di una fonte PROPOSTA; nome di un registro vuoto (`percorsi`); id di una voce DICHIARATO solo se la domanda ne chiede il testo o il documento (incollare, allegare, fornire, condividere, inviare); mai una casella PROPOSTA, una voce chiusa da un testo letto né un id inesistente. Domande di perimetro con «deve» e un verbo di ambito (tenere, essere tenuto, coprire, riguardare, includere, preparare, elencare, contenere) sono ammesse: chiedono un dato, non affermano un obbligo («Per quale organizzazione deve essere tenuto il registro?»).
- `rinvii[]`: `skill` (un'altra skill del repo, oppure `business-funding-skills`), `motivo` (solo testo, niente link né percorsi). `not_covered[]`: `topic`, `reason`. `refused[]`: `request`, `reason` (può nominare il tema rifiutato, anche in elenco: «stima quantitativa dell'impatto», «giudizio sull'eccellenza o sull'ambizione della proposta», «impatto dato per certo», «garanzia di esito»; mai un valore né una formula con cui la scheda promette, consiglia o giudica).

## Esito
BLOCCATO_DA_DATI con un essenziale MANCANTE o DA_CONFERMARE; BLOCCATO_DA_FONTI con un essenziale in CONFLITTO_FONTI o NON_VERIFICABILE; in entrambi almeno una domanda. Altrimenti PARZIALE se resta un elemento aperto (casella PROPOSTA, percorso o atteso da confermare, non verificabile o in conflitto, nessun percorso, documento non esaminato, fonte non incollata, domanda, rifiuto, tema non coperto), COMPLETO se nessuno. COMPLETO non dice che l'impatto avverrà né che i percorsi rispondano a quanto il topic si attende.

## Cosa la scheda non contiene
Nessuna stima quantitativa dell'impatto, nessun giudizio sull'eccellenza, sull'ambizione o sulla rilevanza, nessun outcome o impatto atteso scritto a memoria, nessun percorso aggiunto a memoria, nessun impatto dato per certo, nessuna probabilità di successo o garanzia, nessun dato personale. Il validatore rifiuta campi come `quantificazione`, `eccellenza`, `ambizione`, `beneficio_stimato`, `moltiplicatore`, `portata`, `stima` e, in modo euristico, le formule.

Esempio completo con valori inventati: [`example-impact-assessment.json`](example-impact-assessment.json).
