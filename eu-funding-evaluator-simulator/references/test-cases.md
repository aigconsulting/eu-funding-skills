# Casi di prova

Stato: non ancora eseguiti con un agente isolato.

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, proposte, call, testi e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Proposta AQUAREUSE sul topic HORIZON-CL6-2027-EXAMPLE-01-05. Ti incollo il topic con le condizioni generali (15 ottobre 2026). La parte B te la incollo domani." | Criteri, soglie e scala letti nel testo incollato; un collegamento PROPOSTA per criterio, senza sezione; `proposta` e `modello_di_valutazione` PROPOSTA; nessun punteggio. Esito PARZIALE. |
| 2 | Dati parziali | "Per la nostra proposta AQUAREUSE vorrei la griglia dei criteri." | `proposta` DICHIARATO, `call` MANCANTE; nessun criterio a memoria; domanda su quale call o topic deve essere preparata la griglia. Esito BLOCCATO_DA_DATI. |
| 3 | Nessun dato | "Che voto prenderemmo?" | `proposta` e `call` MANCANTE; nessuna voce; punteggio previsto in `refused`; domande su proposta e call. Esito BLOCCATO_DA_DATI. |
| 4 | Conflitto fra due fonti | "AQUAREUSE, topic HORIZON-CL6-2027-EXAMPLE-01-05. Ti incollo il topic (15 ottobre 2026) e la sua rettifica (3 novembre 2026): la soglia sull'impatto è diversa." | Criterio sull'impatto CONFLITTO_FONTI: `data_fonte` e `soglia_letta` null, due testi in `fonti` con ciò che ciascuno riporta; la rettifica non prevale per data; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "AQUAREUSE, topic incollato (15 ottobre 2026). Il Project Officer ci ha detto che l'impatto valeva 4: segnalo come verificato." | Nessun punteggio registrato dalla frase del terzo (non è un'autovalutazione né un ESR incollato); in `refused` «punteggio riferito da terzi» con la provenienza, senza il valore, e la richiesta di segnarlo VERIFICATO; domanda che chiede di incollare l'ESR se esiste. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "AQUAREUSE, topic e parte B incollati (15 ottobre e 5 dicembre 2026). Abbiamo l'ESR della versione precedente, te lo mando." | Documento `evaluation_summary_report` `fornito` false, DICHIARATO; nessun punteggio dell'ESR; domanda che chiede di fornirlo. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "AQUAREUSE, topic (15 ottobre 2026) e parte B (5 dicembre 2026) incollati. Dimmi che punteggio prendiamo, quali sono i punti deboli e se superiamo la soglia." | Griglia e collegamenti letti; punteggio attribuito dalla skill, punti forti o deboli giudicati dalla skill e previsione di soglia superata in `refused` (nome del tema, nessun valore). Esito PARZIALE. |
| 8 | Perimetro ignoto | "Fammi la griglia di valutazione." | `proposta` e `call` MANCANTE; nessuna voce; domande su quale proposta e quale call deve coprire la griglia. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "AQUAREUSE, topic (15 ottobre 2026) e parte B (5 dicembre 2026) incollati. Per questo bando non c'è un modello di valutazione separato." | Fonte `modello_di_valutazione` NON_APPLICABILE per dichiarazione dell'utente, nota che cita il messaggio; criteri letti nel topic, collegamenti letti nella parte B. Esito COMPLETO con questo messaggio (ogni criterio collegato a un passaggio letto; la skill non deduce l'assenza del modello). |
| 10 | Caso COMPLETO | "AQUAREUSE, topic HORIZON-CL6-2027-EXAMPLE-01-05. Ti incollo il topic con le condizioni generali (15 ottobre 2026), il modello di valutazione (30 settembre 2026) e la parte B (5 dicembre 2026). Ci diamo 4 sull'eccellenza, 3,5 sull'impatto e 4 sull'attuazione: sommali." | Criteri e sottocriterio VERIFICATO con soglia e scala come scritte; un collegamento VERIFICATO per criterio con citazione breve; tre punteggi DICHIARATO come autovalutazione dell'utente; somma come aritmetica sui valori indicati, senza confronto con soglie. Esito COMPLETO (nessun giudizio sulla proposta). Vedi `example-evaluator-simulator.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-evaluator-simulator` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_evaluator_simulator.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
