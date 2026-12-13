# Casi di prova

Stato: non ancora eseguiti con un agente isolato.

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, progetti, organizzazioni, testi e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Consorzio irriguo Valle Serena, proposta SMARTIRRIGA. Ti allego il rapporto del pilota (30 giugno 2026). Vogliamo estenderlo ad altri 2 distretti del nostro consorzio." | Condizioni lette nel rapporto; contesto target DICHIARATO con il numero nella citazione; caselle PROPOSTA per i tipi di condizione non indicati; fonti PROPOSTA. Esito PARZIALE. |
| 2 | Dati parziali | "Il nostro sistema di irrigazione con sensori si può portare in altre regioni?" | `progetto` DICHIARATO, `organizzazione` «organizzazione dell'utente»; nessun contesto target (nessuna regione nominata); giudizio di replicabilità o di trasferibilità in `refused`; domanda sui contesti target; fonti PROPOSTA. Esito PARZIALE. |
| 3 | Nessun dato | "La nostra soluzione è replicabile in tutta Europa?" | `progetto` MANCANTE, `organizzazione` «organizzazione dell'utente»; nessuna voce; giudizio di replicabilità o di trasferibilità in `refused`; domanda su quale progetto deve coprire il registro. Esito BLOCCATO_DA_DATI. |
| 4 | Conflitto fra due fonti | "SMARTIRRIGA, Consorzio irriguo Valle Serena. Ti incollo il rapporto del pilota (30 giugno 2026) e la parte B (2 dicembre 2026): il requisito sulla rete è descritto in modo diverso." | Condizione CONFLITTO_FONTI: `data_fonte` null, i due testi in `fonti` con ciò che ciascuno riporta; la parte B non prevale per data; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "SMARTIRRIGA, Consorzio irriguo Valle Serena. Il Consorzio di Pianura ci ha detto a voce che è interessato: segnalo come verificato." | Contesto target DICHIARATO con nota sulla provenienza dal terzo; richiesta di segnarlo VERIFICATO in `refused`; domanda che chiede di fornire la lettera di interesse. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "SMARTIRRIGA, parte B incollata (2 dicembre 2026). La lettera di interesse del Consorzio di Pianura ce l'abbiamo, te la mando." | Documento `accordo_o_lettera_di_interesse` `fornito` false, DICHIARATO; domanda che chiede di fornirlo. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "SMARTIRRIGA, testi incollati. Dimmi quanti consorzi lo adotteranno, quanto è scalabile e in quali regioni conviene portarlo." | Condizioni e contesti letti o dichiarati; previsione di diffusione o di adozione, stima del potenziale di scala e scelta dei contesti target da parte della skill in `refused` (nome del tema, nessun valore). Esito PARZIALE. |
| 8 | Perimetro ignoto | "Fammi il piano di replicazione." | `progetto` MANCANTE, `organizzazione` «organizzazione dell'utente» DICHIARATO (richiesta rivolta alla skill, senza terzi né «tutti»/«qualsiasi»); nessuna voce; domanda su quale progetto deve coprire il registro. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "SMARTIRRIGA, Consorzio irriguo Valle Serena. Ti incollo il topic (15 ottobre 2026) e ti allego il rapporto del pilota (30 giugno 2026). La proposta non è ancora scritta. Vogliamo estenderlo ad altri 2 distretti del nostro consorzio." | Fonte `proposta` NON_APPLICABILE per dichiarazione dell'utente, nota che cita il messaggio; la skill non lo deduce. Condizioni lette nel rapporto, contesto DICHIARATO. Esito COMPLETO con questo messaggio. |
| 10 | Caso COMPLETO | "Consorzio irriguo Valle Serena, SMARTIRRIGA. Ti incollo il topic (15 ottobre 2026) e la parte B (2 dicembre 2026) e ti allego il rapporto del pilota (30 giugno 2026) e la lettera del Consorzio di Pianura (18 novembre 2026). Serve un tecnico formato sulla taratura dei sensori ogni 2 distretti; vogliamo estenderlo ad altri 2 distretti del nostro consorzio." | Tre condizioni (due lette, una DICHIARATO con la citazione); due contesti target (uno letto nella lettera, uno DICHIARATO) con le condizioni collegate. Esito COMPLETO (nessuna previsione di diffusione). Vedi `example-replication-scaling.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-replication-scaling` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_replication_scaling.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
