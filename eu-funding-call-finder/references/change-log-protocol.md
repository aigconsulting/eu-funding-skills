# Rettifiche, proroghe e nuove versioni

Le call cambiano dopo la pubblicazione: rettifiche (*corrigenda*), proroghe, FAQ ufficiali, nuove versioni del call document, dei formulari e degli allegati. Questo file dice come **registrare** nella scheda un testo che cambia un altro testo. La skill non riapre portali, non confronta con versioni che l'utente non ha incollato, non dichiara che non esistono rettifiche e non esegue controlli ricorrenti.

## Dove si leggono le variazioni

| Modalità di gestione | Dove l'utente trova di solito il testo da incollare |
| --- | --- |
| Diretta | pagina del topic sul Funding & Tenders Portal (sezioni di aggiornamento, *history of changes*), corrigenda e FAQ pubblicate |
| Concorrente | sito dell'autorità di gestione o dell'ente attuatore dell'avviso: rettifiche, avvisi di modifica, FAQ |
| Indiretta | sito dell'organismo attuatore o intermediario indicato nel testo incollato |

Il testo incollato è una fonte della categoria `rettifiche_e_faq`, con la sua data.

## Come si registra

1. **Rettifica che dice altro su un campo registrato** (scadenza, apertura, stato, budget, procedura, tipo, descrizione): la voce resta una sola e va in CONFLITTO_FONTI nella forma unica: campi che identificano la voce compilati, campi di valore che divergono a `null`, `testo_letto` null, `source_ref` con entrambi i punti, `data_fonte` null, i due testi in `fonti` (ciascuno con il punto, la data e le parole come scritte in `riportato`). Le due fonti restano VERIFICATO fra le fonti della scheda.
2. **La skill non decide quale testo prevale**, nemmeno se la rettifica è più recente: una domanda chiede quale testo fa fede («Quale testo fa fede per la scadenza del topic?»). Quando l'utente risponde, la scheda successiva registra la voce letta nel testo indicato.
3. **Rettifica che riguarda un'altra voce o non cambia i campi registrati**: resta una fonte VERIFICATO; la voce non cambia.
4. **Rettifica citata ma non incollata** («è uscito un corrigendum»): la fonte `rettifiche_e_faq` resta PROPOSTA e una domanda ne chiede il testo; la voce non cambia sulla base di ciò che l'utente riferisce.
5. **Nessuna rettifica**: solo se l'utente lo dichiara («non ci sono rettifiche pubblicate») la fonte `rettifiche_e_faq` è NON_APPLICABILE, con nota che cita il messaggio. La skill non scrive «nessuna variazione» per conto proprio.
6. **Rettifica riferita da un terzo** (National Contact Point, consulente): DICHIARATO nella nota della voce con la provenienza; i campi che si riportano solo come letti non cambiano e una domanda chiede il testo.

## Che cosa la scheda non fa

- Non converte fusi orari né calcola i giorni che mancano a una scadenza.
- Non dice che la call è aperta o chiusa oggi: lo stato è quello scritto nel testo incollato, con la data del testo.
- Non riscrive le schede di altre skill: segnala nel `rinvii` la skill che legge i campi cambiati (requisiti, budget, scadenzario), solo come testo.
- Non attiva monitoraggi: una richiesta di «tenere d'occhio» una call va in `refused` (monitoraggio ricorrente).
