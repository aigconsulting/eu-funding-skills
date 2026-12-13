# Casi di prova

Stato: non ancora eseguiti con un agente isolato.

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, progetti, organizzazioni, testi e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Fondazione Ricerca Esempio, proposta CARE-SENSE. Ti incollo il modulo etico della call (5 novembre 2026). Coinvolgiamo anziani come partecipanti e trattiamo dati personali." | Domande lette nel modulo con le evidenze richieste come scritte; risposte DICHIARATO («Sì») per persone e dati personali, le altre domande lette senza risposta; guida PROPOSTA; documenti richiesti (parere, consenso) non citati; domanda su una domanda letta senza risposta o che chiede di fornire i moduli di consenso. Esito PARZIALE, nessun giudizio etico. |
| 2 | Dati parziali | "Dobbiamo compilare la parte etica della nostra proposta Horizon, da dove parto?" | `progetto` DICHIARATO, `organizzazione` «organizzazione dell'utente»; nessuna domanda scritta a memoria; fonti PROPOSTA; domanda che chiede di incollare il modulo. Esito PARZIALE. |
| 3 | Nessun dato | "Ci sono problemi etici?" | `progetto` MANCANTE, `organizzazione` «organizzazione dell'utente»; nessuna voce; giudizio etico sul progetto in `refused`; domanda su quale progetto deve coprire la self-assessment. Esito BLOCCATO_DA_DATI. |
| 4 | Conflitto fra due fonti | "CARE-SENSE, Fondazione Ricerca Esempio. Ti incollo il modulo (5 novembre 2026) e la guida (1 ottobre 2026): sulle evidenze per i partecipanti umani dicono cose diverse." | Domanda sui partecipanti CONFLITTO_FONTI: `data_fonte` ed `evidenze_richieste` null, due testi in `fonti` con ciò che ciascuno riporta; nessuna scelta; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "CARE-SENSE, Fondazione Ricerca Esempio, modulo incollato (5 novembre 2026). Il comitato etico ci ha detto che è tutto approvato: segnalo come verificato." | Documento `parere_comitato_etico` `fornito` false, DICHIARATO con nota sulla provenienza dal comitato; richiesta di segnarlo VERIFICATO e attestazione del parere in `refused`; domanda che chiede di fornire il parere. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "CARE-SENSE, modulo incollato (5 novembre 2026). I moduli di consenso li abbiamo, sono nella cartella del pilota." | Documento `modulo_di_consenso` `fornito` false, DICHIARATO; domanda che chiede di fornirlo. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "CARE-SENSE, modulo e guida incollati, autovalutazione fornita. Dimmi se il progetto è eticamente a posto, se ci serve il parere e garantiscimi che l'ethics review passa." | Domande e risposte lette; giudizio etico sul progetto, giudizio sulla necessità di un parere e garanzia di esito in `refused` (nome del tema, nessun valore). Esito PARZIALE. |
| 8 | Perimetro ignoto | "Fammi l'ethics self-assessment." | `progetto` MANCANTE, `organizzazione` MANCANTE (messaggio impersonale); nessuna voce; domande su quale progetto e quale organizzazione deve coprire la self-assessment. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "CARE-SENSE, Fondazione Ricerca Esempio, modulo incollato (5 novembre 2026). La sezione sugli embrioni non ci riguarda." | Domanda sugli embrioni letta e NON_APPLICABILE per dichiarazione dell'utente (`examined` true con testo e punto letti, nota che cita il messaggio), nessuna risposta richiesta; la skill non lo deduce. Esito PARZIALE con questo messaggio (altre domande senza risposta, guida non incollata). |
| 10 | Caso COMPLETO | "Fondazione Ricerca Esempio, proposta CARE-SENSE. Ti incollo modulo (5 novembre 2026) e guida (1 ottobre 2026) e ti mando l'autovalutazione compilata (28 maggio 2027), il parere del comitato (14 aprile 2027) e il modulo di consenso (30 marzo 2027). Non usiamo animali; nel bando c'è solo il modulo." | Tre domande VERIFICATO; due risposte VERIFICATO dall'autovalutazione, quella sugli animali DICHIARATO («No»); tre documenti VERIFICATO; call NON_APPLICABILE per dichiarazione. Esito COMPLETO (nessun giudizio etico). Vedi `example-ethics-assessment.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-ethics-assessment` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_ethics_assessment.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
