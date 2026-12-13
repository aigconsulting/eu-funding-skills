# Modello di scheda di lavoro: lista delle evidenze richieste per un audit

La scheda è un file JSON validato con `python3 scripts/validate_audit_readiness.py scheda.json` (dalla cartella della skill: il validatore e la sua copia di `validator_common.py` stanno in `scripts/`). Tutte le chiavi sono obbligatorie; ciò che l'utente non fornisce è `null` (mai «non indicato», «n.d.», «TBD», «da definire», «-»): il rifiuto dei segnaposto vale per il valore intero del campo. Nessun dato personale di persone fisiche: si indicano ruoli e organizzazioni. La scheda non giudica la prontezza per l'audit né l'adeguatezza delle evidenze e non stima rettifiche o esiti.

Punti del documento: articolo, paragrafo, allegato o Annex del testo incollato si scrivono solo in `source_ref` o `riferimento_fonte`; nelle note e nelle descrizioni niente numeri di articolo né di Annex (nota «letto nel Grant Agreement incollato», `riferimento_fonte` «articolo 20 del Grant Agreement»).

## Livello superiore

| Campo | Contenuto |
| --- | --- |
| `scheda_version` | `"1.0"` |
| `request_summary` | Sintesi o citazione della richiesta (qui si può citare la domanda dell'utente così com'è) |
| `outcome`, `outcome_reason` | `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`; motivo (almeno 15 caratteri) se non COMPLETO, altrimenti `null`; il motivo può nominare i temi rifiutati, mai un valore né una formula con cui la scheda promette, consiglia o giudica |
| `progetto`, `beneficiario` | Fatti essenziali, in quest'ordine di priorità; vedi «Dati essenziali» nella SKILL |
| `controllo` | Fatto non essenziale: tipo e oggetto del controllo come dichiarati o letti nella richiesta dell'auditor; MANCANTE se non detto |
| `evidenze` | Lista di controllo, vedi sotto |
| `documenti`, `fonti_da_consultare`, `questions` | Elenchi, vedi sotto |
| `rinvii`, `not_covered`, `refused` | Elenchi (anche vuoti) |

## Fatto
`value`, `status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI.
- DICHIARATO: `examined` false, `data_fonte` null, nota che cita il messaggio e la data della conversazione («dichiarato nel messaggio dell'utente del 2029-02-14»). Le parole dell'utente si citano tra «…», attribuite a lui; dentro la citazione durate e importi come detti sono ammessi, fuori no. Un fatto riferito da un terzo («il Project Officer ci ha detto») è DICHIARATO con nota sulla provenienza, mai VERIFICATO.
- Soggetto della richiesta (`organizzazione` o `beneficiario`, se la scheda lo registra): «organizzazione dell'utente» DICHIARATO anche per una richiesta rivolta alla skill all'imperativo o senza soggetto («fammi…», «dimmi…», «calcolami…», «controllami…»); MANCANTE solo se il messaggio parla esplicitamente di terzi o di «tutti»/«qualsiasi». Il validatore rifiuta il soggetto MANCANTE quando `request_summary` cita il messaggio tra «…» (o lo riassume in prima persona o all'imperativo) senza terzi né «tutti»/«qualsiasi».
- Dichiarazioni di terzi: DICHIARATO, mai VERIFICATO, con la provenienza nella nota e le parole citate tra «…», nella voce in cui starebbe se lo dicesse l'utente. Un valore che la scheda non ospita (margine o residuo, giudizio, punteggio non da autovalutazione né da ESR) va in `refused` con il nome del tema e la provenienza, senza il valore (il validatore rifiuta un rifiuto che riporta il numero riferito). Una regola o un obbligo riferiti da un terzo non stanno fra quelli letti: voce DICHIARATO con nota sulla provenienza, oppure il solo `refused`.
- Perimetro: `progetto` si apre con la voce minima (DICHIARATO con le parole dell'utente, anche senza nome) quando il messaggio porta un contenuto sul progetto (un fatto, un testo incollato, una call o un programma nominati, una componente descritta); resta MANCANTE solo per una domanda di soli pareri senza alcun contenuto. Il validatore rifiuta `progetto` MANCANTE con voci dichiarate o lette o con un testo incollato ed esaminato.
- VERIFICATO: `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio). Per il solo dato che identifica il progetto (`progetto`) o il controllo (`controllo`) `source_ref` può rimandare al titolo o al frontespizio dei dati; per le voci indica il punto.
- Documento esaminato senza data: `data_fonte` null, al massimo DA_CONFERMARE (o NON_VERIFICABILE) con nota.
- MANCANTE: `value` null. DA_CONFERMARE, NON_VERIFICABILE: `value` null e nota.
- CONFLITTO_FONTI: `value` null, nota, `fonti` con almeno due voci `{source_ref, examined: true, data_fonte, riportato}` distinte; `data_fonte` della voce null. `fonti` è `[]` negli altri stati.
- Voce in CONFLITTO_FONTI (forma unica): restano compilati i campi che identificano la voce (nome, descrizione, titolo, codice, tipo); vanno a null solo i campi di valore che divergono fra i due testi (almeno uno); `examined` true, `testo_letto` null, `source_ref` (e `riferimento_fonte`, se compilato) che nomina entrambi i punti, `data_fonte` null; i due testi in `fonti` e fra le fonti o i documenti della scheda, dove restano ciascuno VERIFICATO con la sua data, anche se della stessa categoria (bando e rettifica, topic e corrigendum: due voci di `fonti_da_consultare`). Una fonte di `fonti_da_consultare` non è mai CONFLITTO_FONTI: il conflitto si registra sulla voce. Una versione successiva o un amendment che diverge resta CONFLITTO_FONTI anche se più recente: la skill non decide quale testo prevale, e una domanda chiede quale fa fede.
- Voce NON_APPLICABILE (per dichiarazione dell'utente, mai dedotta): lo stato lo dà la dichiarazione, con nota che cita il messaggio; una voce letta nel testo incollato resta `examined` true con `source_ref`, `data_fonte`, `testo_letto` e `riferimento_fonte`; vanno a null i soli campi di valore (quelli che con CONFLITTO_FONTI vanno a null se divergono), mentre i campi che identificano la voce (nome, descrizione, titolo, codice, tipo) restano compilati.

## `evidenze[]`
`id`, `area`, `descrizione`, `disponibilita`, `testo_letto`, `riferimento_fonte`, `fonti_ids`, `documenti_ids`, più i campi di stato e fonte.
- `area` (etichette di lavoro, lista chiusa): `costi_del_personale`, `altri_costi_diretti`, `subappalti_e_acquisti`, `costi_indiretti`, `realizzazione_tecnica`, `conservazione_e_accesso`, `altro`.
- `descrizione`: che cosa si chiede, sintesi neutra senza giudizi. `testo_letto`, `riferimento_fonte`: solo se l'evidenza è letta in un testo esaminato.
- `disponibilita` (lista chiusa): `documento_fornito` (documento fornito ed esaminato collegato in `documenti_ids`), `dichiarato_disponibile`, `dichiarato_non_disponibile` (nota che cita il messaggio dell'utente; nessun documento fornito collegato), `null` se non detta (la voce resta aperta); `null` con NON_APPLICABILE. La disponibilità dice che cosa c'è, non se basta.
- Stati (provenienza della richiesta): VERIFICATO, DICHIARATO (resta aperta), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE (per dichiarazione dell'utente). Mai MANCANTE.
- Con il Grant Agreement o la richiesta dell'auditor esaminati la lista riporta almeno un'evidenza.

## `documenti[]`
`id`, `categoria` (`giustificativo_di_costo`, `registro_delle_ore`, `rendiconto_o_report`, `contratto_o_ordine`, `comunicazione_agenzia_o_autorita`, `documento_interno`, `altro`), `descrizione` (del documento, non il contenuto), `fornito`, più i campi di stato e fonte. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE.
- Citato e non fornito: `fornito` false, `examined` false, di solito DICHIARATO, mai VERIFICATO; una domanda può chiederne il testo.
- Fornito solo se il testo è nella conversazione: «ti mando», «te la giro», «ti allego», «ce l'ho» senza il testo incollato = citato e non fornito (`fornito` false), anche se il messaggio lo dà per inviato.
- Fornito: `examined` true; VERIFICATO con data completa, altrimenti DA_CONFERMARE o NON_VERIFICABILE con nota.

## `fonti_da_consultare[]`
Categorie: `grant_agreement`, `allegati_ga`, `richiesta_di_audit`, `linee_guida_programma`, tutte elencate anche nella scheda bloccata. Campi: `id`, `categoria`, `descrizione` (senza contenuti a memoria), `testo_incollato`, `riferimento_fonte`, più i campi di stato e fonte. Stati: PROPOSTA, VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, NON_APPLICABILE (mai CONFLITTO_FONTI: il conflitto si registra sulla voce).
- Testo non incollato (anche se scaricato dal portale, ricevuto o consultato): `testo_incollato` false, `examined` false, PROPOSTA (o NON_APPLICABILE con nota che cita il messaggio dell'utente), `riferimento_fonte` null.
- Fase o atto dichiarati: se l'utente dichiara la fase (proposta in preparazione o in valutazione, bozza della proposta, call non ancora pubblicata) o che l'atto non esiste o non lo riguarda, la fonte che in quella fase non può esistere (Grant Agreement firmato, suoi allegati, amendment durante la proposta) o l'atto dichiarato inesistente è NON_APPLICABILE con nota che cita il messaggio; senza dichiarazione resta PROPOSTA. Un testo che in quella fase esiste già (modello, topic, guida) non è NON_APPLICABILE per la sola fase. Un documento annunciato («la scriveremo», «potrebbe arrivare», «te lo incollo dopo») resta PROPOSTA: la nota di una fonte NON_APPLICABILE non annuncia il testo.
- Testo incollato: `testo_incollato` true, `examined` true, `source_ref`, `data_fonte`; VERIFICATO con `riferimento_fonte`; senza data DA_CONFERMARE con nota.

## Domande, rinvii, rifiuti
- `questions[]`: `id`, `text` (un solo punto interrogativo), `resolves`. Al massimo 3; almeno min(3, essenziali aperti); prima le domande sugli essenziali aperti in ordine `progetto`, `beneficiario`. Con gli essenziali noti e nessun testo incollato, una domanda ha `resolves` = id di una fonte PROPOSTA. `resolves`: nome di un fatto o id di una voce aperta; id di un documento citato e non fornito; id di una fonte PROPOSTA; nome di un registro vuoto (`evidenze`); id di una voce DICHIARATO solo se la domanda ne chiede il testo o il documento (incollare, allegare, fornire, condividere, inviare); mai una voce chiusa né un id inesistente. Domande di perimetro con «deve» e un verbo di ambito (tenere, essere tenuto, coprire, riguardare, includere, preparare, elencare, contenere) sono ammesse: chiedono un dato, non affermano un obbligo («Per quale organizzazione deve essere tenuto il registro?»).
- `rinvii[]`: `skill` (un'altra skill del repo, oppure `business-funding-skills`), `motivo` (solo testo, niente link né percorsi). `not_covered[]`: `topic`, `reason`. `refused[]`: `request`, `reason` (può nominare il tema rifiutato, anche in elenco: «giudizio di prontezza per l'audit», «giudizio di adeguatezza», «stima del rischio di rettifica», «garanzia di esito»; mai un valore né una formula con cui la scheda promette, consiglia o giudica).

## Esito
BLOCCATO_DA_DATI con un essenziale MANCANTE o DA_CONFERMARE; BLOCCATO_DA_FONTI con un essenziale in CONFLITTO_FONTI o NON_VERIFICABILE; in entrambi almeno una domanda. Altrimenti PARZIALE se resta un elemento aperto (controllo non noto, evidenza non chiusa o con disponibilità non detta, nessuna evidenza, documento non esaminato, fonte non incollata, domanda, rifiuto, tema non coperto), COMPLETO se nessuno, con il Grant Agreement VERIFICATO. COMPLETO non dice che il beneficiario sia pronto per l'audit.

## Cosa la scheda non contiene
Nessun giudizio di prontezza, nessun giudizio di adeguatezza o completezza delle evidenze, nessuna stima di rettifiche, tagli, tassi di errore o esiti, nessuna conclusione sull'ammissibilità dei costi, nessuna modifica di documenti, nessun punteggio, probabilità o garanzia, nessun dato personale. Il validatore rifiuta campi come `pronto`, `readiness`, `rettifica`, `esito_audit`, `adeguatezza`, `rischio` e, in modo euristico, le formule.

Esempio completo con valori inventati: [`example-audit-readiness.json`](example-audit-readiness.json).
