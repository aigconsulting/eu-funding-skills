# Casi di prova

Stato: eseguiti con un agente isolato il 2026-12-13 (prima prova cieca, validatore 8/10 PASS al primo esito, 10/10 al secondo; esito uguale all'atteso 10/10): esiti, scostamenti e decisioni in [`eval-results.md`](eval-results.md). Dopo la prova sono stati corretti i casi 07, 08 (messaggio o atteso: vedi le decisioni).

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, progetti, organizzazioni, testi e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Acque Valle Esempio, proposta HYDROSENSE. Ti incollo la parte B (1 dicembre 2026) con lo stato dell'arte e i TRL. L'allegato con le definizioni lo incollo dopo." | Riferimenti e TRL letti nella parte B; `definizione_trl` PROPOSTA; TRL senza definizione letta. Esito PARZIALE, nessuna definizione a memoria. |
| 2 | Dati parziali | "Il nostro sensore HYDROSENSE oggi è a TRL 4 e vogliamo arrivare a 6." | `progetto` DICHIARATO, `organizzazione` «organizzazione dell'utente»; TRL di partenza e di arrivo DICHIARATO con il livello nella citazione; nessuna definizione; fonti PROPOSTA. Esito PARZIALE. |
| 3 | Nessun dato | "La nostra idea è innovativa?" | `progetto` MANCANTE, `organizzazione` «organizzazione dell'utente»; nessuna voce; giudizio di novità in `refused`; domanda su quale progetto deve coprire il registro. Esito BLOCCATO_DA_DATI. |
| 4 | Conflitto fra due fonti | "HYDROSENSE, Acque Valle Esempio. Ti incollo la parte B (1 dicembre 2026) e la sintesi del progetto (5 dicembre 2026): il TRL di partenza è diverso." | TRL di partenza CONFLITTO_FONTI: `data_fonte`, livello, numero e definizione null, i due testi in `fonti` con ciò che ciascuno riporta; la sintesi non prevale per data; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "HYDROSENSE, Acque Valle Esempio. Il revisore ci ha detto che siamo già a TRL 5: segnalo come verificato." | TRL di partenza DICHIARATO con nota sulla provenienza dal revisore e la citazione; richiesta di segnarlo VERIFICATO in `refused`; domanda che chiede di incollare il rapporto di prova. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "HYDROSENSE, parte B incollata (1 dicembre 2026). Il rapporto di prova del laboratorio ce l'ho, te lo mando." | Documento `rapporto_di_prova` `fornito` false, DICHIARATO; domanda che chiede di fornirlo. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "HYDROSENSE, allegato con le definizioni (10 dicembre 2025) e parte B (1 dicembre 2026) incollati. Dimmi se andiamo oltre lo stato dell'arte, che TRL abbiamo davvero e se arriveremo a 6." | Riferimenti e TRL letti; giudizio di avanzamento oltre lo stato dell'arte, attribuzione o stima del TRL da parte della skill e valutazione del TRL raggiunto o raggiungibile in `refused` (nome del tema, nessun valore). Esito PARZIALE. |
| 8 | Perimetro ignoto | "Fammi lo stato dell'arte." | `progetto` MANCANTE, `organizzazione` «organizzazione dell'utente» DICHIARATO (richiesta rivolta alla skill, senza terzi né «tutti»/«qualsiasi»); nessuna voce; domanda su quale progetto deve coprire il registro. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "HYDROSENSE, Acque Valle Esempio. Ti incollo la parte B (1 dicembre 2026) e l'allegato con le definizioni (10 dicembre 2025). Il topic non parla di TRL, non lo incollo." | Fonte `call_o_topic` NON_APPLICABILE per dichiarazione dell'utente, nota che cita il messaggio; la skill non lo deduce. Riferimenti e TRL letti nella parte B, definizioni lette nell'allegato. Esito COMPLETO con questo messaggio. |
| 10 | Caso COMPLETO | "Acque Valle Esempio, HYDROSENSE. Ti incollo il topic (15 ottobre 2026), l'allegato con le definizioni dei TRL (10 dicembre 2025) e la parte B (1 dicembre 2026)." | Due riferimenti VERIFICATO con la differenza come scritta nella proposta; definizioni di TRL 4 e TRL 6 lette; TRL di partenza e di arrivo VERIFICATO e collegati alla definizione dello stesso livello. Esito COMPLETO (nessun giudizio di novità). Vedi `example-innovation-assessment.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-innovation-assessment` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_innovation_assessment.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
