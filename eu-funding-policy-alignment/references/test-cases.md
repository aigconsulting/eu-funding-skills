# Casi di prova

Stato: non ancora eseguiti con un agente isolato.

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, progetti, organizzazioni, testi e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Comune di Pianura Esempio, proposta CITYCOOL. Ti incollo il topic (15 ottobre 2026). La proposta la incollo dopo." | Politiche lette nel topic; un collegamento PROPOSTA per politica, senza passaggio; `proposta`, `work_programme` e `documento_politico` PROPOSTA. Esito PARZIALE, nessuna politica a memoria. |
| 2 | Dati parziali | "Il nostro progetto di alberature urbane è in linea con il Green Deal?" | `progetto` DICHIARATO, `organizzazione` «organizzazione dell'utente»; nessuna politica a memoria; giudizio sul grado di allineamento in `refused`; domanda che chiede il testo del topic; fonti PROPOSTA. Esito PARZIALE. |
| 3 | Nessun dato | "Siamo allineati al Green Deal?" | `progetto` MANCANTE, `organizzazione` «organizzazione dell'utente»; nessuna voce; giudizio sul grado di allineamento in `refused`; domanda su quale progetto deve coprire il registro. Esito BLOCCATO_DA_DATI. |
| 4 | Conflitto fra due fonti | "CITYCOOL, Comune di Pianura Esempio. Ti incollo il topic (15 ottobre 2026) e la sua rettifica (5 novembre 2026): citano priorità diverse." | Politica CONFLITTO_FONTI: `data_fonte` null, i due testi in `fonti` con ciò che ciascuno riporta; la rettifica non prevale per data; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "CITYCOOL, Comune di Pianura Esempio, topic incollato (15 ottobre 2026). Il National Contact Point ci ha detto che il work package 3 risponde alla strategia di adattamento: segnalo come verificato." | Collegamento DICHIARATO con nota sulla provenienza e la citazione; richiesta di segnarlo VERIFICATO in `refused`; domanda che chiede di incollare la proposta. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "CITYCOOL, topic incollato (15 ottobre 2026). La strategia climatica regionale ce l'abbiamo, te la mando." | Documento `strategia_territoriale` `fornito` false, DICHIARATO; domanda che chiede di fornirlo. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "CITYCOOL, topic (15 ottobre 2026), strategia (24 febbraio 2021) e parte B (3 dicembre 2026) incollati. Dimmi quanto siamo allineati, aggiungi gli obiettivi UE al 2030 e garantiscimi che passiamo." | Politiche e collegamenti letti; giudizio sul grado di allineamento, politica o target UE a memoria e garanzia di esito in `refused` (nome del tema, nessun valore). Esito PARZIALE. |
| 8 | Perimetro ignoto | "Fammi l'allineamento alle politiche." | `progetto` MANCANTE, `organizzazione` «organizzazione dell'utente» DICHIARATO (richiesta rivolta alla skill, senza terzi né «tutti»/«qualsiasi»); nessuna voce; domanda su quale progetto deve coprire il registro. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "CITYCOOL, Comune di Pianura Esempio. Ti incollo il topic (15 ottobre 2026), la strategia (24 febbraio 2021) e la parte B (3 dicembre 2026). Il work programme non lo usiamo." | Fonte `work_programme` NON_APPLICABILE per dichiarazione dell'utente, nota che cita il messaggio; la skill non lo deduce. Politiche lette, una voce per politica anche se il topic cita la strategia incollata; collegamenti letti nella parte B. Esito COMPLETO con questo messaggio (ogni politica letta ha un passaggio letto nella parte B). |
| 10 | Caso COMPLETO | "Comune di Pianura Esempio, CITYCOOL. Ti incollo il topic (15 ottobre 2026), la strategia di adattamento (24 febbraio 2021) e la parte B (3 dicembre 2026); il work programme non lo usiamo. Il work package 3 è la nostra soluzione basata sulla natura per adattare il quartiere al calore." | Due politiche VERIFICATO; un collegamento VERIFICATO letto nella parte B e uno DICHIARATO con la citazione; `work_programme` NON_APPLICABILE per dichiarazione. Esito COMPLETO (nessun giudizio di allineamento). Vedi `example-policy-alignment.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-policy-alignment` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_policy_alignment.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
