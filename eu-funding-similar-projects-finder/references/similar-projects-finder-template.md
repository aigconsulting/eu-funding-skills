# Modello di scheda di lavoro: progetti già finanziati vicini al progetto dell'utente

La scheda è un file JSON validato con `python3 scripts/validate_similar_projects_finder.py scheda.json` (dalla cartella della skill: il validatore e la sua copia di `validator_common.py` stanno in `scripts/`). Tutte le chiavi sono obbligatorie; ciò che l'utente non fornisce è `null` (mai «n.d.», «TBD», «-»). Nessun dato personale di persone fisiche: i beneficiari sono enti; per una persona fisica si scrive «persona fisica». La scheda non aggiunge progetti, importi o beneficiari a memoria, non prevede finanziamenti, non classifica i progetti e non calcola medie.

Numeri: in un progetto letto (`examined` true) i numeri di identificativo, periodo, importo e degli altri campi come scritti compaiono nel testo letto (`testo_letto`); in un progetto dichiarato compaiono nella citazione «…» delle parole dell'utente nella nota.

## Livello superiore

| Campo | Contenuto |
| --- | --- |
| `scheda_version` | `"1.0"` |
| `request_summary` | Sintesi o citazione della richiesta |
| `outcome`, `outcome_reason` | `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`; motivo (almeno 15 caratteri) se non COMPLETO, altrimenti `null` |
| `progetto_utente`, `organizzazione` | Fatti essenziali, in quest'ordine di priorità; vedi «Dati essenziali» nella SKILL |
| `progetti` | Registro, vedi sotto (al massimo 6 per gruppo di vicinanza, 24 in tutto) |
| `documenti`, `fonti_da_consultare`, `questions` | Elenchi, vedi sotto |
| `rinvii`, `not_covered`, `refused` | Elenchi (anche vuoti); `not_covered` e `refused` con `topic` e `reason` |

## Fatto
`value`, `status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`, come nelle altre skill del pacchetto: DICHIARATO con nota che cita il messaggio e la data della conversazione; VERIFICATO con `examined` true, `source_ref` e `data_fonte`; MANCANTE con `value` null.

## Progetto (`progetti[]`)

| Campo | Contenuto |
| --- | --- |
| `id` | Identificativo di lavoro (`pr1`, `pr2`…) |
| `banca_dati` | Etichetta di lavoro: `CORDIS`, `Kohesio`, `OpenCoesione`, `KEEP`, `altro` (o `null`) |
| `titolo` | Come scritto nella scheda o detto dall'utente (obbligatorio) |
| `identificativo`, `programma_o_fondo`, `periodo`, `importo`, `beneficiario`, `luogo` | Come scritti o detti, altrimenti `null` |
| `sintesi` | Descrizione neutra («acquisto di una linea automatica, come scritto nella scheda») o `null` |
| `vicinanza` | Etichetta di lavoro, solo per un progetto letto: `vicino`, `parziale`, `diverso`; `null` per un progetto non letto |
| `confronto` | In cosa il progetto è vicino o diverso da quello dell'utente, con i campi letti (almeno 15 caratteri); `null` senza vicinanza |
| `spunto` | Cosa è utile per la proposta o, per un progetto `diverso`, quale aggiornamento dell'idea o quale altro progetto suggerisce (obbligatorio per `diverso`) |
| `testo_letto`, `riferimento_fonte` | Parole della scheda e punto letto (progetto letto); `null` altrimenti |
| `fonti_ids`, `documenti_ids` | Fonti `scheda_progetto_finanziato` esaminate da cui il progetto è letto |
| `status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti` | Stato ed evidenza, come per i fatti |

Ordine del registro: `vicino`, `parziale`, `diverso`, poi i progetti senza vicinanza; dentro ogni gruppo l'ordine di lettura.

## Fonte (`fonti_da_consultare[]`)
`id`, `categoria` (`scheda_progetto_finanziato`), `descrizione`, `testo_incollato` (true anche per una scheda aperta con lo strumento di lettura dell'ambiente), `riferimento_fonte`, stato ed evidenza. Una scheda citata e non letta resta PROPOSTA.

## Documento (`documenti[]`), domanda (`questions[]`)
Come nelle altre skill del pacchetto: documenti `documento_interno` o `altro` con `fornito`; al massimo 3 domande, prima `progetto_utente`, ciascuna con `resolves`.
