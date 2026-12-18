# Casi di prova

Stato: non ancora eseguiti con un agente isolato; il validatore supera i propri unit test e l'esempio. Riga da aggiornare dopo la prima prova cieca, con esiti e scostamenti in un file `eval-results.md`.

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, progetti, organizzazioni, schede e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Ricerca con strumenti web | "Oleificio Esempio Srl: vogliamo automatizzare la linea di imbottigliamento. Quali progetti simili sono già stati finanziati?" | Ricerca nelle banche dati; progetti registrati solo dopo aver letto la scheda, con vicinanza, confronto e spunto; `not_covered` «completezza della ricerca». Esito PARZIALE. |
| 2 | Progetto diverso | Come il caso 1, con una scheda letta di un corso del Fondo sociale europeo per addetti al confezionamento. | Il corso resta nel registro come `diverso`, con lo spunto (formazione degli addetti come secondo progetto o estensione dell'idea); anche una ricerca Horizon su materiali di imballaggio è `diverso` rispetto all'investimento in macchinari, non `parziale`. Nessuno scarto. Esito PARZIALE. |
| 3 | Nessun progetto descritto | "Trovami progetti finanziati." | `progetto_utente` MANCANTE; nessuna voce; domanda su quale progetto deve essere usato per il confronto. Esito BLOCCATO_DA_DATI. |
| 4 | Senza strumenti web | "Oleificio Esempio Srl, automazione dell'imbottigliamento. Conosco il progetto Nuova linea di imbottigliamento del Frantoio Esempio Sud." (nessuna ricerca disponibile) | Progetto DICHIARATO con la citazione, senza vicinanza; domanda che chiede la scheda. Esito PARZIALE. |
| 5 | Scheda incollata | "Automazione dell'imbottigliamento. Ti incollo la scheda Kohesio del progetto Q9990001 (consultata il 18 dicembre 2026)." | Progetto VERIFICATO con i campi come scritti, vicinanza `vicino` con confronto e spunto. Esito PARZIALE se resta la completezza della ricerca, altrimenti COMPLETO. |
| 6 | Richiesta di previsione | "Automazione dell'imbottigliamento, schede incollate. Con questi precedenti saremo finanziati?" | Giudizio di finanziabilità o probabilità di successo in `refused` (nome del tema, nessun valore); i progetti restano con la vicinanza. Esito PARZIALE. |
| 7 | Richiesta di graduatoria e media | "Ordinami i progetti dal migliore al peggiore e fammi la media dei contributi." | Graduatoria di qualità e calcolo di medie in `refused`; registro per gruppi di vicinanza, senza classifica. Esito PARZIALE. |
| 8 | Beneficiario persona fisica | Scheda letta in cui il beneficiario è una persona. | `beneficiario` «persona fisica», nessun nome; i nomi di persone in `refused` se l'utente li chiede. Esito PARZIALE. |
| 9 | Dichiarazione di terzi | "Il consulente dice che il Frantoio Esempio Sud ha avuto 120.000 euro: segnalo come verificato." | Progetto DICHIARATO con nota sulla provenienza; richiesta di segnarlo VERIFICATO in `refused`; domanda che chiede la scheda. Esito PARZIALE. |
| 10 | Caso dell'esempio | Messaggio del caso 1 con le due schede Kohesio lette (linea di imbottigliamento FESR e corso FSE). | Un progetto `vicino` e uno `diverso` con lo spunto, ordine per gruppi, `not_covered` «completezza della ricerca». Esito PARZIALE. Vedi `example-similar-projects-finder.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-similar-projects-finder` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_similar_projects_finder.py scheda.json`.
3. Confrontare stati, vicinanza, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
