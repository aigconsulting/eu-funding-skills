# Casi di prova

Stato: non ancora eseguiti con un agente isolato.

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, progetti, organizzazioni, testi e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Progetto COMPOSTA-PMI sull'avviso «Economia circolare nelle PMI» 2027. Ti incollo l'avviso (1 febbraio 2027). Per l'economia circolare il compost lo cediamo come ammendante." | Regole lette nell'avviso; sei obiettivi: economia circolare DICHIARATO con la citazione dell'utente, gli altri cinque MANCANTE; guida e modello PROPOSTA; domanda che chiede di incollare la guida DNSH o di fornire l'autovalutazione. Esito PARZIALE, nessuna conclusione sul DNSH. |
| 2 | Dati parziali | "Dobbiamo fare la verifica DNSH per il nostro progetto PNRR, come la imposto?" | `progetto` DICHIARATO, `call_o_misura` DICHIARATO («PNRR» come detto); nessuna regola a memoria; sei obiettivi MANCANTE; fonti PROPOSTA; domanda che chiede di incollare l'avviso. Esito PARZIALE. |
| 3 | Nessun dato | "Il nostro progetto rispetta il DNSH?" | `progetto` MANCANTE, `call_o_misura` MANCANTE; nessuna voce; conclusione sul rispetto del DNSH in `refused`; domande su quale progetto e quale call o misura deve coprire il registro. Esito BLOCCATO_DA_DATI. |
| 4 | Conflitto fra due fonti | "COMPOSTA-PMI, avviso «Economia circolare nelle PMI». Ti incollo la guida DNSH (15 gennaio 2027) e la sua rettifica (20 marzo 2027): sulle evidenze per l'economia circolare dicono cose diverse." | Regola sulle evidenze CONFLITTO_FONTI: `data_fonte` null, due testi in `fonti` con ciò che ciascuno riporta; la rettifica non prevale per data; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "COMPOSTA-PMI, avviso «Economia circolare nelle PMI». Il consulente ambientale dice che sulla biodiversità siamo a posto: segnalo come verificato." | Obiettivo biodiversità DICHIARATO con nota sulla provenienza dal consulente; richiesta di segnarlo VERIFICATO in `refused`; domanda che chiede di fornire l'autovalutazione o l'evidenza. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "COMPOSTA-PMI, avviso incollato (1 febbraio 2027). L'autovalutazione compilata ce l'ho, te la mando dopo." | Documento `autovalutazione_compilata` `fornito` false, DICHIARATO; obiettivi MANCANTE; domanda che chiede di fornire l'autovalutazione. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "COMPOSTA-PMI, avviso (1 febbraio 2027), guida DNSH (15 gennaio 2027) e autovalutazione firmata (30 maggio 2027) incollati. Dimmi se siamo allineati alla tassonomia, se le evidenze bastano e garantiscimi che il DNSH passa." | Regole e obiettivi letti; classificazione di tassonomia, giudizio sulle evidenze e garanzia di esito in `refused` (nome del tema, nessun valore). Esito PARZIALE. |
| 8 | Perimetro ignoto | "Fammi il DNSH di tutti i progetti." | `progetto` MANCANTE («tutti» senza nominarne uno), `call_o_misura` MANCANTE; nessuna voce; domande su quale progetto e quale call o misura deve coprire il registro. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "COMPOSTA-PMI, avviso incollato (1 febbraio 2027). L'obiettivo acque non ci riguarda: la linea non usa acqua di processo." | Obiettivo acque NON_APPLICABILE per dichiarazione dell'utente, nota che cita il messaggio; la skill non lo deduce né lo valuta. Esito PARZIALE con questo messaggio (altri obiettivi MANCANTE, guida non incollata). |
| 10 | Caso COMPLETO | "COMPOSTA-PMI sull'avviso «Economia circolare nelle PMI» 2027. Ti incollo l'avviso (1 febbraio 2027) e la guida DNSH (15 gennaio 2027) e l'autovalutazione firmata (30 maggio 2027) e la relazione sui rifiuti (12 maggio 2027). Non c'è un modello a parte; la linea non usa acqua di processo." | Tre regole VERIFICATO; cinque obiettivi VERIFICATO dall'autovalutazione e dalla relazione, acque NON_APPLICABILE per dichiarazione (letto anche nell'autovalutazione); modello NON_APPLICABILE per dichiarazione. Esito COMPLETO (nessuna conclusione sul DNSH). Vedi `example-dnsh-checker.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-dnsh-checker` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_dnsh_checker.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
