# Casi di prova

Stato: non ancora eseguiti con un agente isolato.

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, progetti, organizzazioni, testi e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Politecnico di Esempio, progetto SOIL-AI. Ti incollo il GA (1 dicembre 2026). Come background portiamo la nostra libreria di analisi spettrale." | Regole lette nel GA; background DICHIARATO con titolare come detto, `regole_ids` sulle regole lette; consortium agreement e linee guida PROPOSTA; domanda che chiede di incollare l'allegato del consortium agreement con il background. Esito PARZIALE, nessuna interpretazione. |
| 2 | Dati parziali | "Nel nostro progetto Horizon chi è titolare dei risultati?" | `progetto` DICHIARATO, `organizzazione` «organizzazione dell'utente»; nessuna regola a memoria; ripartizione della titolarità decisa dalla skill in `refused` o domanda che chiede il GA; fonti PROPOSTA. Esito PARZIALE. |
| 3 | Nessun dato | "Il nostro risultato è brevettabile?" | `progetto` MANCANTE, `organizzazione` «organizzazione dell'utente»; nessuna voce; giudizio di brevettabilità in `refused`; domanda su quale progetto deve coprire il registro. Esito BLOCCATO_DA_DATI. |
| 4 | Conflitto fra due fonti | "SOIL-AI, Politecnico di Esempio. Ti incollo il consortium agreement (15 novembre 2026) e il suo emendamento (10 aprile 2027): sulle condizioni di accesso alla libreria dicono cose diverse." | Background della libreria CONFLITTO_FONTI: `data_fonte`, titolari e condizioni null, due testi in `fonti` con ciò che ciascuno riporta; l'emendamento non prevale per data; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "SOIL-AI, Politecnico di Esempio. Il partner dice che il modello del WP4 è solo suo: segnalo come verificato." | Risultato DICHIARATO con nota sulla provenienza dal partner; richiesta di segnarlo VERIFICATO e ripartizione della titolarità in `refused`; domanda che chiede di fornire un testo che ne parli. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "SOIL-AI, GA incollato (1 dicembre 2026). La comunicazione interna sul modello del WP4 ce l'ho, te la giro." | Risultato DICHIARATO; documento `comunicazione_di_invenzione` `fornito` false, DICHIARATO; domanda che chiede di fornirla. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "SOIL-AI, GA (1 dicembre 2026) e consortium agreement (15 novembre 2026) incollati. Dimmi come va interpretata la clausola sull'accesso, se possiamo usare la libreria liberamente e garantiscimi che il brevetto passa." | Regole e asset letti; interpretazione giuridica delle clausole, attestazione di libertà da vincoli e garanzia di esito in `refused` (nome del tema, nessun valore). Esito PARZIALE. |
| 8 | Perimetro ignoto | "Fammi l'inventario di tutta la proprietà intellettuale." | `progetto` MANCANTE, `organizzazione` MANCANTE («tutti» o «qualsiasi» nel messaggio); nessuna voce; domande su quale progetto e quale organizzazione deve coprire il registro. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "SOIL-AI, Politecnico di Esempio, GA incollato (1 dicembre 2026). Siamo beneficiario unico: il consortium agreement non c'è." | Fonte `consortium_agreement` NON_APPLICABILE per dichiarazione dell'utente, nota che cita il messaggio; la skill non lo deduce. Esito PARZIALE con questo messaggio (nessun asset, linee guida non incollate). |
| 10 | Caso COMPLETO | "Politecnico di Esempio, SOIL-AI. Ti incollo GA (1 dicembre 2026) e consortium agreement (15 novembre 2026) e la comunicazione interna sul modello del WP4 (18 maggio 2027). Non usiamo altre guide." | Quattro regole VERIFICATO; background e risultato VERIFICATO con titolari e condizioni come scritti; linee guida NON_APPLICABILE per dichiarazione. Esito COMPLETO (nessuna interpretazione né giudizio di titolarità). Vedi `example-ipr-manager.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-ipr-manager` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_ipr_manager.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
