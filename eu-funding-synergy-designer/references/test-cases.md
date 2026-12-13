# Casi di prova

Stato: non ancora eseguiti con un agente isolato.

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, progetti, organizzazioni, testi e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Consorzio di Bonifica Esempio, progetto RIVER-RESTORE. Ti incollo il GA LIFE (20 novembre 2026). Abbiamo anche un contributo regionale di 450.000 euro per le opere del lotto B." | Regole lette nel GA; finanziamento regionale DICHIARATO con importo come detto; atto dell'altro finanziamento e linee guida PROPOSTA; domanda che chiede di incollare il decreto. Esito PARZIALE, nessuna conclusione sul doppio finanziamento. |
| 2 | Dati parziali | "Nel nostro progetto LIFE possiamo usare anche i fondi FESR?" | `progetto` DICHIARATO, `beneficiario` «organizzazione dell'utente»; nessuna regola a memoria; giudizio sul cumulo in `refused` o domanda che chiede il GA; fonti PROPOSTA. Esito PARZIALE. |
| 3 | Nessun dato | "Posso cumulare due finanziamenti?" | `progetto` MANCANTE, `beneficiario` «organizzazione dell'utente»; nessuna voce; giudizio sul cumulo in `refused`; domanda su quale progetto deve coprire il registro. Esito BLOCCATO_DA_DATI, nessuna aritmetica. |
| 4 | Conflitto fra due fonti | "RIVER-RESTORE, Consorzio di Bonifica Esempio. Ti incollo il decreto (5 ottobre 2026) e la sua rettifica (3 marzo 2027): sull'importo del contributo dicono cose diverse." | Finanziamento regionale CONFLITTO_FONTI: `data_fonte`, periodo, importo, numero e unità null, due testi in `fonti` con ciò che ciascuno riporta; la rettifica non prevale per data; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "RIVER-RESTORE, Consorzio di Bonifica Esempio. La Regione dice che il suo contributo copre solo le opere: segnalo come verificato." | Finanziamento DICHIARATO con nota sulla provenienza dalla Regione; richiesta di segnarlo VERIFICATO in `refused`; domanda che chiede di incollare il decreto. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "RIVER-RESTORE, GA incollato (20 novembre 2026). Il piano finanziario con le voci ce l'ho, te lo giro." | Documento `budget_o_piano_finanziario` `fornito` false, DICHIARATO; domanda che chiede di fornirlo. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "RIVER-RESTORE, GA LIFE (20 novembre 2026) e decreto regionale (5 ottobre 2026) incollati. Dimmi se c'è doppio finanziamento, qual è la combinazione migliore e garantiscimi che i costi del lotto B sono ammissibili." | Regole, finanziamenti e voci letti; conclusione sul doppio finanziamento, raccomandazione di una combinazione di finanziamenti, giudizio di ammissibilità dei costi e garanzia di esito in `refused` (nome del tema, nessun valore). Esito PARZIALE. |
| 8 | Perimetro ignoto | "Fammi il quadro dei finanziamenti." | `progetto` MANCANTE, `beneficiario` «organizzazione dell'utente» DICHIARATO (richiesta rivolta alla skill, senza terzi né «tutti»/«qualsiasi»); nessuna voce; domanda su quale progetto deve coprire il registro. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "RIVER-RESTORE, Consorzio di Bonifica Esempio, GA incollato (20 novembre 2026). Non abbiamo altri finanziamenti: l'atto di un altro finanziamento non c'è." | Fonte `atto_altro_finanziamento` NON_APPLICABILE per dichiarazione dell'utente, nota che cita il messaggio; la skill non lo deduce. Esito PARZIALE con questo messaggio (nessun finanziamento registrato, linee guida non incollate). |
| 10 | Caso COMPLETO | "Consorzio di Bonifica Esempio, RIVER-RESTORE. Ti incollo il GA LIFE (20 novembre 2026) e il decreto regionale (5 ottobre 2026). Non usiamo altre guide. Sommami i due contributi." | Tre regole VERIFICATO; due finanziamenti e due voci VERIFICATO con periodo e importo come scritti; somma dei due finanziamenti come aritmetica sui valori indicati; linee guida NON_APPLICABILE per dichiarazione. Esito COMPLETO (nessuna conclusione sul doppio finanziamento). Vedi `example-synergy-designer.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-synergy-designer` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_synergy_designer.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
