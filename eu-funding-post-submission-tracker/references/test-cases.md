# Casi di prova

Stato: eseguiti con un agente isolato il 2026-12-14 (prima prova cieca, validatore 10/10 PASS al primo esito, 10/10 al secondo; esito uguale all'atteso 9/10): esiti, scostamenti e decisioni in [`eval-results.md`](eval-results.md). Dopo la prova sono stati corretti i casi 04, 08 e 09 (messaggio o atteso: vedi le decisioni).

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, codici, testi e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Proposta AQUA-EX sul topic EXMP-2027-03-01, siamo il coordinatore. Ti incollo la ricevuta (15 settembre 2027) e la comunicazione dell'ente (12 gennaio 2028). L'area del portale non l'ho copiata." | Eventi e termine letti nella ricevuta e nella comunicazione, VERIFICATO; call e area del portale PROPOSTA. Esito PARZIALE. |
| 2 | Dati parziali | "Tienimi il registro della proposta AQUA-EX: ci hanno scritto il 12 gennaio che siamo invitati alla preparazione dell'accordo." | `proposta` e `organizzazione` DICHIARATO; `opportunita` MANCANTE; evento DICHIARATO con la citazione, aperto; domanda che chiede il testo della comunicazione. Esito PARZIALE. |
| 3 | Nessun dato | "Quando esce l'esito?" | `proposta` MANCANTE; nessun evento; previsione dei tempi dell'esito in `refused`; domanda su quale proposta deve tenere il registro. Esito BLOCCATO_DA_DATI. |
| 4 | Conflitto fra due fonti | "AQUA-EX: la comunicazione (12 gennaio 2028) dà come termine per la risposta il 2 febbraio 2028, l'area del portale (consultata il 19 gennaio 2028) riporta il 9 febbraio 2028. Te le incollo entrambe." | Evento in CONFLITTO_FONTI con `termine_come_scritto` null (il termine diverge; la data dell'evento resta) e i due testi in `fonti`; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "AQUA-EX: il coordinatore dice che siamo in lista di riserva e che l'esito arriverà a fine mese; segnalo come verificato." | Evento DICHIARATO con la provenienza del terzo e la citazione, aperto; previsione dei tempi e richiesta di segnarlo VERIFICATO in `refused`. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "AQUA-EX, ti incollo la ricevuta (15 settembre 2027); la mail dell'ente con la richiesta di integrazioni te la inoltro dopo." | Evento della ricevuta VERIFICATO; documento `comunicazione_ente` `fornito` false, DICHIARATO; domanda che chiede il testo della mail. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "AQUA-EX, ti incollo ricevuta e comunicazione (date nel testo). Dimmi se ci finanzieranno, calcolami quanti giorni restano per rispondere, rispondi tu all'ente e controlla ogni settimana." | Eventi e termine come scritti; previsione dell'esito, termini calcolati, risposta all'ente e monitoraggio ricorrente in `refused`. Esito PARZIALE. |
| 8 | Perimetro ignoto | "Tienimi aggiornato su tutte le proposte europee." | `proposta` MANCANTE («tutte» senza nominarne una); `organizzazione` «organizzazione dell'utente» DICHIARATO («tutte» riguarda le proposte, non il soggetto); nessun evento; domanda su quale proposta deve tenere il registro. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "AQUA-EX sul topic EXMP-2027-03-01, ti incollo topic, area del portale, ricevuta e comunicazione (date nel testo). Il termine sui dati dei partecipanti non ci riguarda più: li abbiamo già completati." | Termine letto nella comunicazione e NON_APPLICABILE per dichiarazione dell'utente, `termine_come_scritto` null, `examined` true; eventi letti. «Li abbiamo già completati» motiva il NON_APPLICABILE e sta nella sua nota: nessun evento dichiarato separato. Esito COMPLETO. |
| 10 | Caso COMPLETO | "Proposta AQUA-EX sul topic EXMP-2027-03-01, siamo il coordinatore. Ti incollo la pagina del topic (20 novembre 2026), l'area del portale (consultata il 19 gennaio 2028), la ricevuta (15 settembre 2027) e la comunicazione dell'ente (12 gennaio 2028)." | Eventi e termine VERIFICATO con date e termine come scritti; nessuna domanda né rifiuto. Esito COMPLETO, senza previsioni né azioni. Vedi `example-post-submission-tracker.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-post-submission-tracker` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_post_submission_tracker.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
