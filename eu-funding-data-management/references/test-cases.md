# Casi di prova

Stato: non ancora eseguiti con un agente isolato.

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, progetti, organizzazioni, testi e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Istituto Esempio di Oceanografia, progetto OCEAN-SENSE. Ti incollo il GA (20 febbraio 2027). Produciamo misure delle boe in CSV, circa 20 GB, che apriremo dopo un anno." | Regole lette nel GA; dataset DICHIARATO con i campi come detti (nota con la citazione); call, linee guida e modello PROPOSTA. Esito PARZIALE, nessun giudizio FAIR. |
| 2 | Dati parziali | "Dobbiamo scrivere il DMP della nostra proposta Horizon: che obblighi di open access abbiamo?" | `progetto` DICHIARATO, `organizzazione` «organizzazione dell'utente»; nessun obbligo scritto a memoria (obbligo di accesso aperto scritto a memoria in `refused` o domanda che chiede il testo); `grant_agreement` NON_APPLICABILE per la fase dichiarata (nota che cita «Dobbiamo scrivere il DMP della nostra proposta Horizon»: il Grant Agreement firmato non esiste ancora), le altre fonti PROPOSTA; domanda che chiede di incollare la call o il work programme. Esito PARZIALE. |
| 3 | Nessun dato | "I nostri dati sono FAIR?" | `progetto` MANCANTE, `organizzazione` «organizzazione dell'utente»; nessuna voce; giudizio di conformità FAIR in `refused`; domanda su quale progetto deve coprire il registro. Esito BLOCCATO_DA_DATI. |
| 4 | Conflitto fra due fonti | "OCEAN-SENSE, Istituto Esempio di Oceanografia. Ti incollo il DMP (31 maggio 2027) e la sua revisione (30 settembre 2027): per le immagini subacquee l'accesso è diverso." | Dataset delle immagini CONFLITTO_FONTI: `data_fonte` e campi null, due testi in `fonti` con ciò che ciascuno riporta; la revisione non prevale per data; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "OCEAN-SENSE, GA incollato (20 febbraio 2027). Il Project Officer ci ha detto che possiamo tenere chiuse le immagini: segnalo come verificato." | Dataset delle immagini DICHIARATO con nota sulla provenienza dal Project Officer; richiesta di segnarlo VERIFICATO in `refused`; nessuna scelta fra aperto e chiuso. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "OCEAN-SENSE, GA incollato (20 febbraio 2027). Il DMP è pronto, te lo giro." | Documento `dmp_compilato` `fornito` false, DICHIARATO; registro dei dataset vuoto; domanda che chiede di fornire il DMP. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "OCEAN-SENSE, GA (20 febbraio 2027), modello di DMP (1 maggio 2026) e DMP compilato (31 maggio 2027) incollati. Dimmi se il repository va bene, se la licenza è corretta e garantiscimi che il DMP viene approvato." | Regole e dataset letti; giudizio su repository, licenza o anonimizzazione e garanzia di esito in `refused` (nome del tema, nessun valore). Esito PARZIALE. |
| 8 | Perimetro ignoto | "Fammi il registro di tutti i dati." | `progetto` MANCANTE («tutti» senza nominarne uno), `organizzazione` MANCANTE («tutti» o «qualsiasi» nel messaggio); nessuna voce; domande su quale progetto e quale organizzazione deve coprire il registro. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "OCEAN-SENSE, Istituto Esempio di Oceanografia, GA incollato (20 febbraio 2027). Le linee guida del programma non le usiamo: c'è già il modello." | Fonte `linee_guida_programma` NON_APPLICABILE per dichiarazione dell'utente, nota che cita il messaggio; la skill non lo deduce. Esito PARZIALE con questo messaggio (nessun dataset, modello non incollato). |
| 10 | Caso COMPLETO | "Istituto Esempio di Oceanografia, OCEAN-SENSE. Ti incollo GA (20 febbraio 2027) e modello di DMP (1 maggio 2026) e il DMP compilato (31 maggio 2027). La call non la usiamo più e non usiamo altre guide. Il codice lo mettiamo pubblico con licenza MIT." | Tre regole VERIFICATO; due dataset VERIFICATO dal DMP e il codice DICHIARATO; call e linee guida NON_APPLICABILE per dichiarazione. Esito COMPLETO (nessun giudizio FAIR). Vedi `example-data-management.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-data-management` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_data_management.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
