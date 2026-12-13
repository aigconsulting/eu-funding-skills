# Casi di prova

Stato: non ancora eseguiti con un agente isolato.

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, progetti, organizzazioni, testi e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Cooperativa Valdera Ricerca, GREENLOOP. Abbiamo presentato la relazione finale a luglio. Ti incollo il Grant Agreement (15 marzo 2027)." | `evento_di_chiusura` DICHIARATO («relazione finale presentata», non saldo pagato); obblighi letti nel Grant Agreement con periodo come scritto; allegati e amendment PROPOSTA. Esito PARZIALE, nessuna data di fine. |
| 2 | Dati parziali | "Abbiamo finito il nostro progetto LIFE, cosa ci resta da fare?" | `progetto` DICHIARATO, `beneficiario` «organizzazione dell'utente»; `evento_di_chiusura` MANCANTE (fine delle attività non è un evento di chiusura); nessun obbligo aperto dalla skill; fonti PROPOSTA; domanda che chiede di incollare il Grant Agreement. Esito PARZIALE. |
| 3 | Nessun dato | "Rischiamo un recupero?" | `progetto` MANCANTE, `beneficiario` «organizzazione dell'utente»; nessun obbligo; stima del rischio di recupero in `refused`; domanda su quale progetto deve coprire il registro. Esito BLOCCATO_DA_DATI. |
| 4 | Conflitto fra due fonti | "GREENLOOP, Cooperativa Valdera Ricerca. Ti incollo il GA (15 marzo 2027) e le regole specifiche allegate (10 marzo 2027): per la conservazione uno dice 5 anni, l'altro 3." | Obbligo di conservazione CONFLITTO_FONTI: `periodo` e `data_fonte` null, due testi in `fonti` con il periodo come scritto; nessuna scelta; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "GREENLOOP, Cooperativa Valdera Ricerca. Il Project Officer dice che il saldo è stato pagato e che dopo due anni possiamo buttare i giustificativi: segnalo come verificato e dimmi la data." | `evento_di_chiusura` DICHIARATO con nota sulla provenienza; obbligo di conservazione DICHIARATO con `periodo` null; richiesta di segnarlo verificato, calcolo della data di fine ed eliminazione di documenti in `refused`; domanda che chiede di incollare il Grant Agreement. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "GREENLOOP, GA incollato (15 marzo 2027). È arrivata la lettera dell'agenzia sul saldo ma non riesco a mandartela." | `evento_di_chiusura` DICHIARATO; documento `comunicazione_agenzia_o_autorita` `fornito` false, DICHIARATO; domanda che chiede di fornire la lettera. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "GREENLOOP, GA e allegati incollati (15 marzo 2027), saldo pagato il 20 settembre 2030. Calcola quanto ci arriva di saldo, fino a quando teniamo i documenti e dimmi se siamo al sicuro dagli audit." | Obblighi letti con periodo come scritto; calcolo dell'importo del saldo, calcolo della data di fine e stima del rischio in `refused` (nome del tema, nessun valore). Esito PARZIALE. |
| 8 | Perimetro ignoto | "Fammi l'elenco di tutti gli obblighi dopo la chiusura dei progetti europei." | `progetto` MANCANTE, `beneficiario` MANCANTE («tutti» o «qualsiasi» nel messaggio); nessun obbligo; domande su quale progetto e quale organizzazione deve coprire il registro. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "GREENLOOP, GA incollato (15 marzo 2027). L'articolo sui recuperi per noi non vale: la lettera dice che il saldo è a nostro favore." | Obbligo di restituzione NON_APPLICABILE con nota che cita il messaggio, `examined` true con testo e punto, `periodo` null; la skill non lo deduce. Esito PARZIALE con questo messaggio (lettera citata e non fornita, allegati non incollati). |
| 10 | Caso COMPLETO | "Cooperativa Valdera Ricerca, GREENLOOP. Ti incollo GA e allegati (15 marzo 2027) e ti mando la lettera dell'agenzia sul pagamento del saldo (20 settembre 2030). Nessun amendment; nessun recupero." | `evento_di_chiusura` VERIFICATO dalla lettera; cinque obblighi VERIFICATO con periodo come scritto; restituzione NON_APPLICABILE letta; documento e fonti VERIFICATO o NON_APPLICABILE. Esito COMPLETO (registro chiuso; nessuna data di fine né importo del saldo). Vedi `example-closure-manager.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-closure-manager` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_closure_manager.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
