# Come leggere le fonti della domanda

Protocollo di lettura: dice **dove** si leggono gli elementi e i termini della domanda, non **quali** sono. Nessun elemento, limite, formato o termine entra nella scheda da questo file: si legge solo nei testi che l'utente incolla (categorie `call_o_avviso`, `modello_della_proposta`, `guida_del_portale_o_del_programma`) o si registra come dichiarato.

## Sequenza di lettura

1. **Identità dell'opportunità**: codice o titolo della call, del topic o dell'avviso, come detto dall'utente o letto nel testo incollato.
2. **Testi operativi incollati**: pagina della call o del topic, avviso, call document, modello della proposta, guida del portale o del programma. Per ciascuno la data o la versione scritta nel testo; senza data la fonte resta DA_CONFERMARE.
3. **Rettifiche e versioni successive**: se un testo incollato dice cosa diversa da un altro sulla stessa voce (termine, limite, allegato), la voce è in CONFLITTO_FONTI e una domanda chiede quale testo fa fede: la skill non sceglie la versione più recente.
4. **Registro**: per ogni elemento o termine letto, `testo_letto` con le parole del testo, `riferimento_fonte` con il punto (campo, sezione, pagina), `source_ref` e `data_fonte` della fonte.

## Che cosa non si ricava

- Lo schema documentale di un altro programma, di un'altra call dello stesso programma o di un'edizione precedente.
- Termini, fusi orari, finestre, limiti di pagine, formati, lingue o allegati da una brochure, da una pagina generale o dalla memoria.
- Documenti richiesti solo dopo la selezione o alla firma della convenzione, se il testo letto non li chiede alla domanda.
- Date interne, scadenze intermedie o calendari: un termine interno è solo quello fissato dall'utente.
- Disponibilità del portale, apertura delle candidature, proroghe o esiti.

Una fonte necessaria non incollata resta PROPOSTA e gli elementi che dipendono da essa non si aprono; un elemento detto dall'utente resta DICHIARATO e aperto finché non si legge.
