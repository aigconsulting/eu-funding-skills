# Protocollo dei controlli prima dell'invio

Questo protocollo dice **come** si registra un controllo; non contiene requisiti, limiti, formati o termini di alcuna call. Ogni requisito si legge solo nei testi che l'utente incolla (categorie `call_o_avviso`, `guida_del_portale_o_del_programma`, `modello_della_proposta`); ogni riscontro si legge solo nei file del pacchetto incollati (documenti `file_del_pacchetto`).

## Provenienza

- Requisito: `testo_letto` con le parole del testo, `riferimento_fonte` con il punto, `condizione_come_scritta` (limite, formato, firma, soggetto tenuto) come scritta; i numeri compaiono nel testo letto.
- File: descrizione, versione o data come scritte nel file o dette dall'utente; un file citato e non incollato è `fornito` false e non regge un riscontro.
- Se due testi incollati dicono cose diverse sullo stesso requisito (topic e guida, topic e rettifica), la voce è in CONFLITTO_FONTI e una domanda chiede quale testo fa fede: la skill non sceglie la versione più recente.

## Riscontro

| Valore | Quando | Chiude la voce |
| --- | --- | --- |
| `riscontrato` | nel file incollato si osserva l'elemento richiesto; `evidenza` dice che cosa e dove | sì, se il file è datato (VERIFICATO) |
| `non_riscontrato` | nel file incollato l'elemento richiesto non si osserva | sì, se il file è datato |
| `dichiarato` | l'utente dice che l'elemento c'è, senza il file (nota con la sua citazione) | no |
| `da_confermare` | il file incollato non basta a dirlo (allegato richiamato e non incollato, campo illeggibile) | no |
| `null` | file non incollato, voce in conflitto o non applicabile, termine | (termine: sì, se letto) |

## Termini

Un termine si riporta come scritto (`condizione_come_scritta`, con il fuso solo se scritto), senza riscontro né evidenza: la skill non confronta date, non conta i giorni che mancano e non dice se si è in tempo.

## Non-equivalenze

- Requisito riscontrato in un file ≠ file caricato correttamente sul portale.
- Nessun controllo non riscontrato ≠ domanda pronta per l'invio, completa, conforme o ammissibile.
- Scheda COMPLETO ≠ domanda inviata: la skill non accede al portale, non carica, non firma e non invia.
