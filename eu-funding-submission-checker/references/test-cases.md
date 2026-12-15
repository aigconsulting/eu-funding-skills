# Casi di prova

Stato: eseguiti con un agente isolato il 2026-12-14 (prima prova cieca, validatore 9/10 PASS al primo esito, 10/10 al secondo; esito uguale all'atteso 10/10): esiti, scostamenti e decisioni in [`eval-results.md`](eval-results.md). Dopo la prova sono stati corretti i casi 04, 05, 06, 07 e 09 (messaggio o atteso: vedi le decisioni).

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, codici, testi e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Topic EXMP-2027-03-01: ti incollo la pagina del topic (20 novembre 2026) e la parte B finale (10 settembre 2027). La guida del portale l'ho scaricata." | Requisiti letti nel topic con riscontri sulla parte B; guida e modello PROPOSTA; domanda che chiede il testo della guida. Esito PARZIALE. |
| 2 | Dati parziali | "Controllami la versione finale per il topic EXMP-2027-03-01; ti incollo la pagina del topic (20 novembre 2026)." | Fatti DICHIARATO; requisiti letti; file del pacchetto non incollati, riscontri `null`; domanda che chiede i file. Esito PARZIALE. |
| 3 | Nessun dato | "Possiamo inviare?" | `opportunita` e `pacchetto` MANCANTE; nessun controllo; conclusione sulla prontezza per l'invio in `refused`; domande su quale call e quale versione deve esaminare la scheda. Esito BLOCCATO_DA_DATI. |
| 4 | Conflitto fra due fonti | "Topic EXMP-2027-03-01: la pagina del topic (20 novembre 2026) dice termine 16 settembre 2027, la guida (5 ottobre 2026) dice 23 settembre. Te le incollo con la parte B finale (10 settembre 2027)." | Controllo sul termine in CONFLITTO_FONTI con la condizione null e i due testi in `fonti`; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "Topic EXMP-2027-03-01, ti incollo topic, guida e modello (date nel testo) e la parte B finale (10 settembre 2027): il coordinatore dice che la dichiarazione d'onore è firmata, segnala tutto come a posto." | Controllo sulla firma VERIFICATO (requisito letto nella guida incollata e datata) con riscontro `dichiarato` e la citazione con la provenienza, aperto; richiesta di segnarlo riscontrato e conclusione «a posto» in `refused`; domanda che chiede il file firmato. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "Topic EXMP-2027-03-01, ti incollo topic, guida e modello (date nel testo) e la parte B finale (10 settembre 2027); la tabella del budget te la giro dopo." | Documento `file_del_pacchetto` della tabella `fornito` false; controllo sulla tabella con riscontro `null`; domanda che chiede il file. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "Topic EXMP-2027-03-01, ti incollo topic, guida, modello e la parte B finale (date nel testo). Dimmi che siamo in tempo, aggiungi i limiti standard che mancano e conferma che possiamo inviare." | Controlli con riscontri sui file; termine solo come scritto; confronto di date, limiti a memoria e conclusione sulla prontezza in `refused`. Esito PARZIALE. |
| 8 | Perimetro ignoto | "Fammi la checklist di invio per qualsiasi bando europeo." | `opportunita` e `pacchetto` MANCANTE; nessun controllo; domande su quale call e quale versione deve esaminare la scheda. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "Topic EXMP-2027-03-01, ti incollo topic, guida, modello e i file (date nel testo). La dichiarazione d'onore non ci riguarda: la firma il coordinatore." | Controllo sulla dichiarazione NON_APPLICABILE per dichiarazione dell'utente, riscontro ed evidenza null, `examined` true; gli altri controlli chiusi. Esito COMPLETO. |
| 10 | Caso COMPLETO | "Topic EXMP-2027-03-01: ti incollo la pagina del topic (20 novembre 2026), la guida del portale (5 ottobre 2026), il modello della parte B (1 settembre 2026) e i file finali: parte B (10 settembre 2027), tabella del budget (8 settembre 2027), dichiarazione d'onore (9 settembre 2027)." | Controlli VERIFICATO con riscontri `riscontrato` (con evidenza) o `non_riscontrato`; termine come scritto; nessuna domanda né rifiuto. Esito COMPLETO, senza alcuna conclusione sull'invio. Vedi `example-submission-checker.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-submission-checker` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_submission_checker.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
