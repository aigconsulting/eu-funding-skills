# Protocollo degli eventi e dei termini

Questo protocollo dice **come** si registra un evento dopo l'invio; non contiene fasi, tempi o termini di alcun programma. Ogni evento e ogni termine si leggono solo nei testi che l'utente incolla (ricevuta, comunicazioni dell'ente, risposte dell'organizzazione, pagina o area del portale, call) oppure si registrano come dichiarati dall'utente, e in tal caso restano aperti.

## Evento

| Campo | Contenuto |
| --- | --- |
| `tipo_evento` | etichetta di lavoro: `ricevuta_di_presentazione`, `comunicazione_dell_ente`, `richiesta_di_chiarimenti_o_integrazioni`, `esito_comunicato`, `invito_alla_preparazione_dell_accordo`, `risposta_dell_organizzazione`, `altro` |
| `descrizione` | l'evento come scritto nel testo o detto dall'utente (l'etichetta di stato del portale com'è) |
| `data_come_scritta` | la data dell'atto o del messaggio come scritta o detta; i numeri compaiono nel testo letto o nella citazione |
| `testo_letto`, `riferimento_fonte` | le parole del testo e il punto |

Le etichette sono categorie di lavoro, non una sequenza obbligata: ricevuta, valutazione, esito, invito all'accordo, firma e pagamento non sono tappe universali e nessuna si deduce da un'altra né dal silenzio.

## Termine

Un termine si riporta come scritto (`termine_come_scritto`), anche se relativo («entro 10 giorni dal ricevimento»): la skill non lo converte in una data, non conta i giorni che mancano e non ricava termini di risposta, riesame o ricorso da altri programmi. Un termine detto dall'utente è DICHIARATO e resta aperto finché non si legge.

## Che cosa la skill non fa

- Non prevede l'esito né i tempi («a breve», «dovrebbe arrivare»), non interpreta un silenzio.
- Non propone né esegue azioni (risposte, firme, caricamenti, ricorsi) e non dice di averle eseguite.
- Non monitora: nessuna ricerca ricorrente, nessun promemoria, nessun controllo di caselle o portali. Il registro vale per i testi incollati in questa conversazione; l'assenza di eventi nel registro non prova che non ce ne siano.
- Se due testi incollati riportano cose diverse sullo stesso evento (comunicazione e area del portale), la voce è in CONFLITTO_FONTI e una domanda chiede quale testo fa fede.
