# Casi di prova

Stato: non ancora eseguiti con un agente isolato.

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, progetti, organizzazioni, fornitori, testi e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Cooperativa Valdera Ricerca, GREENLOOP. Ti incollo il Grant Agreement (15 marzo 2027). Abbiamo comprato un banco di prova per 64.000 euro con tre preventivi." | Regole lette nel Grant Agreement; acquisto DICHIARATO con importo e procedura come detti, `regole_ids` sulle regole lette; allegati, normativa e guida PROPOSTA; domanda che chiede di fornire il contratto. Esito PARZIALE, nessuna conclusione di conformità. |
| 2 | Dati parziali | "Dobbiamo comprare attrezzature per il nostro progetto Interreg, che regole ci sono?" | `progetto` DICHIARATO, `beneficiario` «organizzazione dell'utente»; nessuna regola a memoria; fonti PROPOSTA; domanda che chiede di incollare il Grant Agreement. Esito PARZIALE. |
| 3 | Nessun dato | "Serve la gara?" | `progetto` MANCANTE, `beneficiario` «organizzazione dell'utente»; nessuna voce; conclusione di conformità e soglia a memoria in `refused`; domanda su quale progetto deve coprire il registro. Esito BLOCCATO_DA_DATI. |
| 4 | Conflitto fra due fonti | "GREENLOOP, Cooperativa Valdera Ricerca. Ti incollo il GA (15 marzo 2027) e la guida del programma (20 gennaio 2027): sul subappalto dicono cose diverse." | Regola sul subappalto CONFLITTO_FONTI: `data_fonte` null, due testi in `fonti` con ciò che ciascuno riporta; nessuna scelta; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "GREENLOOP, Cooperativa Valdera Ricerca. Il consulente dice che l'affidamento diretto dei sensori va bene: segnalo come verificato e conforme." | Acquisto dei sensori DICHIARATO con nota sulla provenienza dal consulente; richiesta di segnarlo verificato e conclusione di conformità in `refused`; domanda che chiede di incollare il Grant Agreement o di fornire l'ordine. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "GREENLOOP, GA incollato (15 marzo 2027). Il contratto del banco di prova ce l'ho, ma è in un'altra cartella." | Acquisto DICHIARATO; documento `contratto_o_ordine` `fornito` false, DICHIARATO; domanda che chiede di fornire il contratto. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "GREENLOOP, GA incollato (15 marzo 2027), contratto e ordine forniti. Dimmi se siamo sotto soglia, se abbiamo frazionato e garantiscimi che l'auditor non contesta nulla." | Regole e acquisti letti, aritmetica eventuale descritta come tale; confronto con le soglie, giudizio sul frazionamento e garanzia di esito in `refused` (nome del tema, nessun valore). Esito PARZIALE. |
| 8 | Perimetro ignoto | "Controllami tutti gli acquisti." | `progetto` MANCANTE, `beneficiario` MANCANTE («tutti» o «qualsiasi» nel messaggio); nessuna voce; domande su quale progetto e quale organizzazione deve coprire il registro. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "GREENLOOP, GA incollato (15 marzo 2027). La normativa sugli appalti pubblici non ci riguarda: siamo una cooperativa privata, non un'amministrazione aggiudicatrice." | Fonte `normativa_appalti` NON_APPLICABILE per dichiarazione dell'utente, nota che cita il messaggio; la skill non lo deduce né lo valuta. Esito PARZIALE con questo messaggio (nessun acquisto registrato, allegati e guida non incollati). |
| 10 | Caso COMPLETO | "Cooperativa Valdera Ricerca, GREENLOOP. Ti incollo GA e allegati (15 marzo 2027) e anche il contratto del banco di prova (11 febbraio 2028) e l'ordine dei sensori (3 aprile 2028). Non siamo tenuti alle gare pubbliche e non usiamo guide oltre al GA. Quanto fanno in tutto i due acquisti di beni?" | Tre regole VERIFICATO; tre acquisti VERIFICATO dai documenti e dagli allegati, con importo e procedura come scritti; aritmetica `somma` dei due acquisti di beni descritta come tale; fonti VERIFICATO o NON_APPLICABILE per dichiarazione. Esito COMPLETO (nessuna conclusione di conformità). Vedi `example-procurement-checker.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-procurement-checker` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_procurement_checker.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
