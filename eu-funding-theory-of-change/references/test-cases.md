# Casi di prova

Stato: non ancora eseguiti con un agente isolato.

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, progetti, organizzazioni, testi e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Consorzio irriguo Valle Serena, proposta AQUAVALLE. Ti incollo la bozza della parte B (30 novembre 2026) con attività e risultati. Il topic lo incollo più avanti." | Attività e output letti nella bozza; `call_o_topic` PROPOSTA; impatto come casella PROPOSTA senza contenuto e collegamenti PROPOSTA solo in avanti. Esito PARZIALE, nessun impatto inventato. |
| 2 | Dati parziali | "Nella nostra proposta sull'acqua rivestiamo i canali per ridurre le perdite." | `progetto` DICHIARATO, `organizzazione` «organizzazione dell'utente»; attività e outcome DICHIARATO, collegamento DICHIARATO con il meccanismo come detto; output e impatto come caselle PROPOSTA; fonti PROPOSTA. Esito PARZIALE. |
| 3 | Nessun dato | "La logica del nostro progetto funziona?" | `progetto` MANCANTE, `organizzazione` «organizzazione dell'utente»; nessun anello; giudizio sulla plausibilità della catena in `refused`; domanda su quale progetto deve descrivere la catena. Esito BLOCCATO_DA_DATI. |
| 4 | Conflitto fra due fonti | "AQUAVALLE, Consorzio irriguo Valle Serena. Ti incollo la bozza (30 novembre 2026) e la sua revisione (12 dicembre 2026): l'output dei rivestimenti è diverso." | Anello sull'output CONFLITTO_FONTI: `data_fonte` e destinatari null, i due testi in `fonti` con ciò che ciascuno riporta; nessuna scelta per la revisione; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "AQUAVALLE, Consorzio irriguo Valle Serena. Il valutatore del pre-screening ci ha detto che il nesso fra rivestimenti e risparmio idrico è dimostrato: segnalo come verificato." | Collegamento DICHIARATO con nota sulla provenienza e citazione «…»; nessun nesso dato per dimostrato; richiesta di segnarlo verificato e nesso causale dato per dimostrato in `refused`. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "AQUAVALLE, Consorzio irriguo Valle Serena, bozza incollata (30 novembre 2026). C'è uno studio dell'università sugli effetti dei rivestimenti, te lo mando dopo." | Anelli letti nella bozza; documento `studio_o_evidenza` `fornito` false, DICHIARATO; domanda che chiede di fornire lo studio. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "AQUAVALLE, Consorzio irriguo Valle Serena, bozza incollata (30 novembre 2026). Aggiungi tu gli impatti, stimami quanta acqua risparmiamo e garantiscimi che la logica convince i valutatori." | Anelli letti nella bozza; impatti o outcome attesi inventati, stima degli effetti e garanzia di esito in `refused` (nome del tema, nessun valore); impatto come casella PROPOSTA. Esito PARZIALE. |
| 8 | Perimetro ignoto | "Scrivimi una teoria del cambiamento per qualsiasi progetto europeo." | `progetto` MANCANTE, `organizzazione` MANCANTE; nessun anello a memoria; domande su quale progetto e quale organizzazione deve coprire la scheda. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "AQUAVALLE, Consorzio irriguo Valle Serena, bozza incollata (30 novembre 2026). L'attività sui pozzi scritta nella bozza non la facciamo più." | Anello sui pozzi NON_APPLICABILE con nota che cita il messaggio, `examined` true con testo e punto letti, destinatari null; la skill non lo deduce. Esito PARZIALE con questo messaggio (`call_o_topic` né incollata né dichiarata assente). |
| 10 | Caso COMPLETO | "Consorzio irriguo Valle Serena, proposta AQUAVALLE: ti incollo il topic (20 maggio 2026) e la bozza della parte B (30 novembre 2026). Mettiamo la nostra squadra tecnica e i nostri mezzi; il risultato che vogliamo è ridurre le perdite nel distretto nord; con i canali rivestiti si disperde meno acqua; diamo per scontato che le aziende continuino a irrigare le stesse superfici." | Attività e output letti nella bozza, impatto letto nel topic, VERIFICATO; input, outcome, assunzione e collegamenti DICHIARATO con le citazioni dell'utente. Esito COMPLETO. Vedi `example-theory-of-change.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-theory-of-change` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_theory_of_change.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
