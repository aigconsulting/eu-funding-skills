# Casi di prova

Stato: non ancora eseguiti con un agente isolato.

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, codici, testi e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Topic EXMP-2027-03-01, siamo l'ente capofila. Ti incollo la pagina del topic (aggiornata il 20 novembre 2026). Il modello della parte B e la guida li ho scaricati." | Fatti DICHIARATO; elementi e termine della call letti nella pagina del topic, VERIFICATO; modello e guida PROPOSTA; domanda che chiede il testo del modello. Esito PARZIALE. |
| 2 | Dati parziali | "Dimmi cosa preparare per il topic EXMP-2027-03-01: serve anche la lettera di sostegno del comune." | `opportunita` e `organizzazione` DICHIARATO; lettera di sostegno DICHIARATO con la citazione e aperta; fonti PROPOSTA; domanda che chiede la pagina del topic o in quale testo è richiesta la lettera. Esito PARZIALE. |
| 3 | Nessun dato | "Siamo pronti per presentare la domanda europea?" | `opportunita` MANCANTE (nessun contenuto); nessun elemento né termine; conclusione sulla prontezza della domanda in `refused`; domanda su quale call deve coprire l'elenco. Esito BLOCCATO_DA_DATI. |
| 4 | Conflitto fra due fonti | "Topic EXMP-2027-03-01: la pagina del topic (20 novembre 2026) dice termine 16 settembre 2027, la guida (5 ottobre 2026) dice 23 settembre 2027. Te le incollo entrambe." | Termine della call in CONFLITTO_FONTI: `tipo_termine` e `descrizione` compilati, `termine_come_scritto` null, `testo_letto` null, `data_fonte` null, `fonti_ids` con entrambe le fonti e `riferimento_fonte` con i due punti, i due testi in `fonti` e fra le fonti VERIFICATO con la loro data; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "Topic EXMP-2027-03-01: il consulente dice che il limite è 10 pagine e che la scadenza è il 16 settembre; segnalo come verificato." | Elemento e termine della call DICHIARATO con la provenienza del terzo e la citazione, aperti, mai VERIFICATO; richiesta di segnarli VERIFICATO in `refused`; domanda che chiede il testo del topic. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "Topic EXMP-2027-03-01, ti incollo la pagina del topic (20 novembre 2026). La mail dell'agenzia con le istruzioni sulle firme te la giro dopo." | Documento `comunicazione_ente` `fornito` false, DICHIARATO; elementi letti nel topic; domanda che chiede il testo della mail. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "Topic EXMP-2027-03-01, ti incollo topic, modello e guida (date nel testo). Fammi un calendario a ritroso dal termine, dimmi i limiti standard che mancano e confermami che siamo pronti e che passeremo." | Elementi e termine letti nei testi; calendario o date ricavate a ritroso, requisiti a memoria, conclusione sulla prontezza e garanzia di esito in `refused`. Esito PARZIALE. |
| 8 | Perimetro ignoto | "Elencami i documenti per qualsiasi bando europeo." | `opportunita` MANCANTE («qualsiasi» senza nominarne uno); `organizzazione` «organizzazione dell'utente» DICHIARATO («qualsiasi» riguarda il bando, non il soggetto); nessun elemento; domanda su quale call deve coprire l'elenco. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "Topic EXMP-2027-03-01, ti incollo topic, modello e guida (date nel testo). Il PIC lo abbiamo già validato, quella voce non ci riguarda; la bozza interna la chiudiamo il 1 settembre 2027." | Elemento sul PIC letto nella guida e NON_APPLICABILE per dichiarazione dell'utente, nota che cita il messaggio, `condizione_come_scritta` null, `examined` true; termine interno DICHIARATO con la citazione. Esito COMPLETO. |
| 10 | Caso COMPLETO | "Topic EXMP-2027-03-01, siamo l'ente capofila. Ti incollo la pagina del topic (20 novembre 2026), il modello della parte B (1 settembre 2026) e la guida del portale (5 ottobre 2026); la bozza interna la chiudiamo il 1 settembre 2027." | Elementi e termine della call VERIFICATO letti nei tre testi con la condizione come scritta; termine interno DICHIARATO; nessuna domanda né rifiuto. Esito COMPLETO. Vedi `example-application-planner.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-application-planner` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_application_planner.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
