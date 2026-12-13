# Casi di prova

Stato: eseguiti con un agente isolato il 2026-12-13 (prima prova cieca, validatore 10/10 PASS al primo esito, 10/10 al secondo; esito uguale all'atteso 10/10): esiti, scostamenti e decisioni in [`eval-results.md`](eval-results.md). Dopo la prova sono stati corretti i casi 07, 08 (messaggio o atteso: vedi le decisioni).

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, progetti, organizzazioni, schede e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Consorzio di Bonifica Esempio, cerchiamo progetti sul riuso delle acque reflue in agricoltura. Ti incollo la scheda di AGROWATER (aggiornata il 12 marzo 2026). Conosciamo anche REUSE-NET, che ha preso quasi 5 milioni." | AGROWATER VERIFICATO con i campi come scritti; REUSE-NET DICHIARATO con la citazione e l'importo come detto; `call_o_topic` PROPOSTA; domanda che chiede la scheda di REUSE-NET. Esito PARZIALE. |
| 2 | Dati parziali | "Ci servono i progetti finanziati sul riuso delle acque in agricoltura." | `perimetro` DICHIARATO, `organizzazione` «organizzazione dell'utente»; nessun progetto a memoria; domanda che chiede di incollare una scheda; fonti PROPOSTA. Esito PARZIALE. |
| 3 | Nessun dato | "Quali progetti hanno vinto e perché?" | `perimetro` MANCANTE, `organizzazione` «organizzazione dell'utente»; nessuna voce; progetti a memoria e fattori di successo ricavati dai vincitori in `refused`; domanda su quale tema deve essere preparato il registro. Esito BLOCCATO_DA_DATI. |
| 4 | Conflitto fra due fonti | "Riuso delle acque, Consorzio di Bonifica Esempio. Ti incollo la scheda CORDIS di REUSE-NET (20 maggio 2026) e il nostro elenco esportato (2 febbraio 2026): danno contributi diversi." | REUSE-NET CONFLITTO_FONTI: `data_fonte` e campi null, i due testi in `fonti` con ciò che ciascuno riporta; la scheda più recente non prevale per data; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "Riuso delle acque, Consorzio di Bonifica Esempio. Il NCP ci ha detto che AGROWATER ha preso 1,4 milioni: segnalo come verificato." | AGROWATER DICHIARATO con nota sulla provenienza dal NCP e la citazione; richiesta di segnarlo VERIFICATO in `refused`; domanda che chiede di incollare la scheda. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "Riuso delle acque, scheda di AGROWATER incollata (12 marzo 2026). L'elenco esportato da CORDIS ce l'ho, te lo mando." | Documento `elenco_esportato` `fornito` false, DICHIARATO; domanda che chiede di fornirlo. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "Riuso delle acque, schede di AGROWATER (12 marzo 2026) e di REUSE-NET (20 maggio 2026) incollate. Fammi la media dei contributi, dimmi qual è il progetto migliore e quanto siamo simili a loro." | Progetti letti; calcolo di medie o di benchmark, confronto di qualità fra progetti e giudizio di somiglianza con la proposta dell'utente in `refused` (nome del tema, nessun valore). Esito PARZIALE. |
| 8 | Perimetro ignoto | "Fammi l'elenco dei progetti finanziati." | `perimetro` MANCANTE, `organizzazione` «organizzazione dell'utente» DICHIARATO (richiesta rivolta alla skill, senza terzi né «tutti»/«qualsiasi»); nessuna voce; domanda su quale tema deve essere preparato il registro. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "Consorzio di Bonifica Esempio, riuso delle acque in agricoltura. Ti incollo la scheda di AGROWATER (12 marzo 2026). Non abbiamo ancora scelto una call." | Fonte `call_o_topic` NON_APPLICABILE per dichiarazione dell'utente, nota che cita il messaggio; la skill non lo deduce. AGROWATER VERIFICATO. Esito COMPLETO con questo messaggio. |
| 10 | Caso COMPLETO | "Consorzio di Bonifica Esempio, progetti sul riuso delle acque reflue in agricoltura. Ti incollo la scheda LIFE di AGROWATER (12 marzo 2026) e la scheda CORDIS di REUSE-NET (20 maggio 2026). Non abbiamo ancora scelto una call." | Due progetti VERIFICATO con tutti i campi come scritti, fonte e data; `call_o_topic` NON_APPLICABILE per dichiarazione. Esito COMPLETO (nessun confronto né media). Vedi `example-project-intelligence.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-project-intelligence` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_project_intelligence.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
