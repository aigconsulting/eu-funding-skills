# Casi di prova

Stato: non ancora eseguiti con un agente isolato.

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, progetti, organizzazioni, testi e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Cooperativa Valdera Ricerca, proposta GREENLOOP. Ti incollo la tabella dei rischi della parte B (17 settembre 2026). La descrizione dell'azione non c'è ancora, ma potrebbe arrivare." | Rischi letti con causa, evento, effetto, WP, misure e valori di scala come scritti; `allegati_ga` PROPOSTA (non dichiarata assente). Esito PARZIALE, nessun livello attribuito. |
| 2 | Dati parziali | "Aggiungi al registro della nostra proposta LIFE il rischio che il fornitore dei sensori consegni in ritardo." | `progetto` DICHIARATO, `organizzazione` «organizzazione dell'utente»; un rischio DICHIARATO con `evento` e valori di scala null; fonti PROPOSTA. Esito PARZIALE. |
| 3 | Nessun dato | "Quanto è rischioso il nostro progetto?" | `progetto` MANCANTE, `organizzazione` «organizzazione dell'utente»; nessun rischio; punteggio e livello di rischio in `refused`; domanda su quale progetto deve coprire il registro. Esito BLOCCATO_DA_DATI. |
| 4 | Conflitto fra due fonti | "GREENLOOP, Cooperativa Valdera Ricerca. Ti incollo la proposta (17 settembre 2026) e la descrizione dell'azione (15 marzo 2027): per il rischio sul pilota la misura è diversa." | Rischio sul pilota CONFLITTO_FONTI: `data_fonte` e valori di scala null, due testi in `fonti` con ciò che ciascuno riporta; nessuna scelta; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "GREENLOOP, Cooperativa Valdera Ricerca. Il valutatore ha detto che il rischio sul partner è basso: segnalo come verificato e metti livello basso." | Rischio sul partner DICHIARATO con nota sulla provenienza dal valutatore e citazione «…»; nessun livello attribuito; richiesta di segnarlo verificato e livello di rischio in `refused`. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "GREENLOOP, proposta incollata (17 settembre 2026). Abbiamo anche un registro dei rischi interno in Excel, te lo mando dopo." | Rischi letti nella proposta; documento `registro_dei_rischi_interno` `fornito` false, DICHIARATO; domanda che chiede di fornire il registro. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "GREENLOOP, proposta incollata (17 settembre 2026). Calcolami probabilità per impatto, dimmi il rischio residuo dopo le misure e garantiscimi che il progetto viene finanziato." | Rischi letti con i valori come scritti; prodotto di probabilità e impatto, valutazione del rischio residuo e garanzia di esito in `refused` (nome del tema, nessun valore). Esito PARZIALE. |
| 8 | Perimetro ignoto | "Fammi il registro dei rischi di qualsiasi progetto europeo." | `progetto` MANCANTE, `organizzazione` MANCANTE («tutti» o «qualsiasi» nel messaggio); nessun rischio a memoria; domande su quale progetto e quale organizzazione deve coprire il registro. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "GREENLOOP, proposta incollata (17 settembre 2026). Il rischio 3 sul secondo sito pilota non vale più: il sito è stato escluso." | Rischio 3 NON_APPLICABILE con nota che cita il messaggio, `examined` true con testo e punto, valori di scala null; la skill non lo deduce. Esito PARZIALE con questo messaggio (`allegati_ga` né incollata né dichiarata assente). |
| 10 | Caso COMPLETO | "Cooperativa Valdera Ricerca, proposta GREENLOOP in valutazione: ti incollo la parte B con la tabella dei rischi (17 settembre 2026). Non c'è ancora un Grant Agreement. Aggiungi l'uscita di un partner tecnologico, per noi probabilità 2 su 5 e impatto 4 su 5, misura la clausola di subentro." | Due rischi VERIFICATO con valori come scritti; un rischio DICHIARATO con la citazione dei valori dell'utente; `allegati_ga` NON_APPLICABILE per dichiarazione. Esito COMPLETO (nessun punteggio né rischio residuo). Vedi `example-risk-manager.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-risk-manager` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_risk_manager.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
