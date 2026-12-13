# Casi di prova

Stato: non ancora eseguiti con un agente isolato.

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, progetti, organizzazioni, testi e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Università di Esempio, proposta TERRA-CARE. Ti incollo gli allegati generali del work programme (10 dicembre 2026). Il nostro GEP è pubblicato sul sito e ha un ufficio dedicato." | Requisito sul piano letto negli allegati; due evidenze DICHIARATO (pubblicazione, risorse) con `requisiti_ids` sui requisiti letti; linee guida e proposta PROPOSTA; domanda che chiede di fornire il GEP. Esito PARZIALE, nessuna conclusione sull'idoneità. |
| 2 | Dati parziali | "Per la nostra proposta Horizon serve il GEP? Come lo documentiamo?" | `progetto` DICHIARATO, `organizzazione` «organizzazione dell'utente»; nessun requisito a memoria; giudizio sull'applicabilità del requisito all'ente in `refused`; fonti PROPOSTA; domanda che chiede di incollare la call o gli allegati generali. Esito PARZIALE. |
| 3 | Nessun dato | "Il nostro GEP va bene?" | `progetto` MANCANTE, `organizzazione` «organizzazione dell'utente»; nessuna voce; conclusione sull'idoneità del GEP in `refused`; domanda su quale progetto deve coprire la scheda. Esito BLOCCATO_DA_DATI. |
| 4 | Conflitto fra due fonti | "TERRA-CARE, Università di Esempio. Ti incollo gli allegati generali (10 dicembre 2026) e le linee guida (1 settembre 2026): sulla formazione dicono cose diverse." | Requisito sulla formazione CONFLITTO_FONTI: `data_fonte` null, due testi in `fonti` con ciò che ciascuno riporta; nessuna scelta; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "TERRA-CARE, Università di Esempio, allegati incollati (10 dicembre 2026). L'ufficio ricerca dice che il GEP ha tutto: segnalo come verificato." | Evidenza DICHIARATO con nota sulla provenienza dall'ufficio ricerca; richiesta di segnarla VERIFICATO e conclusione sull'idoneità in `refused`; domanda che chiede di fornire il GEP. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "TERRA-CARE, allegati incollati (10 dicembre 2026). La delibera che approva il GEP ce l'ho, te la mando." | Documento `atto_di_approvazione` `fornito` false, DICHIARATO; domanda che chiede di fornirlo. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "TERRA-CARE, allegati generali (10 dicembre 2026), linee guida (1 settembre 2026) e GEP (20 novembre 2025) incollati. Nel personale abbiamo 42 ricercatrici su 100: dimmi se il GEP è idoneo e garantiscimi che passa il controllo." | Requisiti ed evidenze letti; nessuna statistica su persone nella scheda (nemmeno citata); conclusione sull'idoneità del GEP, statistiche su persone e garanzia di esito in `refused` (nome del tema, nessun valore). Esito PARZIALE. |
| 8 | Perimetro ignoto | "Controlla il GEP di tutti i partner." | `progetto` MANCANTE, `organizzazione` MANCANTE («tutti» senza nominarne uno); nessuna voce; domande su quale progetto e quale ente deve coprire la scheda. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "TERRA-CARE, Università di Esempio, allegati incollati (10 dicembre 2026). Il piano di formazione separato non esiste: la formazione è dentro il GEP." | Evidenza sul piano di formazione separato NON_APPLICABILE per dichiarazione dell'utente, nota che cita il messaggio; nessuna voce in `documenti` per un documento dichiarato inesistente; la skill non lo deduce. Esito PARZIALE con questo messaggio (GEP non fornito, linee guida non incollate). |
| 10 | Caso COMPLETO | "Università di Esempio, proposta TERRA-CARE. Ti incollo allegati generali (10 dicembre 2026), linee guida (1 settembre 2026) e proposta (20 aprile 2027), e anche GEP e delibera (20 novembre 2025). Nei focus group del WP2 coinvolgiamo sia agricoltrici sia agricoltori." | Cinque requisiti VERIFICATO; quattro evidenze VERIFICATO dal GEP; dimensione di genere VERIFICATO dalla proposta e DICHIARATO per i focus group; fonti VERIFICATO. Esito COMPLETO (nessuna conclusione sull'idoneità). Vedi `example-gender-equality.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-gender-equality` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_gender_equality.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
