# Casi di prova

Stato: non ancora eseguiti con un agente isolato.

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, progetti, organizzazioni, testi e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Cooperativa Valdera Ricerca, GREENLOOP. Ti incollo il Grant Agreement (15 marzo 2027). Nel primo periodo abbiamo speso 180.000 euro di personale." | Periodi e contenuti letti nel Grant Agreement con termine come scritto; costo di personale DICHIARATO con la citazione; allegati, amendment e guida PROPOSTA. Esito PARZIALE, nessuna conclusione sull'ammissibilità. |
| 2 | Dati parziali | "Dobbiamo fare il primo report del nostro progetto Erasmus+, che cosa serve?" | `progetto` DICHIARATO, `beneficiario` «organizzazione dell'utente»; nessun periodo né contenuto a memoria; fonti PROPOSTA; domanda che chiede di incollare il Grant Agreement. Esito PARZIALE. |
| 3 | Nessun dato | "Questi costi sono ammissibili?" | `progetto` MANCANTE, `beneficiario` «organizzazione dell'utente»; nessuna voce; calcolo dell'ammissibilità in `refused`; domanda su quale progetto deve coprire la scheda. Esito BLOCCATO_DA_DATI. |
| 4 | Conflitto fra due fonti | "GREENLOOP, Cooperativa Valdera Ricerca. Ti incollo il GA (15 marzo 2027) e la guida del programma (20 gennaio 2027): per la relazione periodica uno dice 60 giorni, l'altra 90." | Periodo con termine CONFLITTO_FONTI: `termine` e `data_fonte` null, due testi in `fonti` con data e termine come scritti; nessuna scelta; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "GREENLOOP, Cooperativa Valdera Ricerca. Il Project Officer ci ha detto che i 45.000 euro di viaggi sono accettati: segnalo come verificato." | Costo DICHIARATO con fase `sostenuto_dichiarato` (non `accettato_dall_agenzia`), nota sulla provenienza dal Project Officer e citazione con l'importo; richiesta di segnarlo verificato in `refused`; domanda che chiede di incollare il Grant Agreement o di fornire la comunicazione. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "GREENLOOP, GA incollato (15 marzo 2027). L'agenzia ci ha mandato la lettera sui costi accettati del primo periodo, ma non ce l'ho sotto mano." | Documento `comunicazione_agenzia_o_autorita` `fornito` false, DICHIARATO; nessun costo in fase `accettato_dall_agenzia`; domanda che chiede di fornire la lettera. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "GREENLOOP, GA incollato (15 marzo 2027). Applica il 25% di costi indiretti, dimmi quanto ci spetta e garantiscimi che la Commissione accetta tutto." | Periodi e contenuti letti; tasso forfettario a memoria, calcolo del contributo e garanzia di esito in `refused` (nome del tema, nessun valore); nessuna percentuale nelle voci. Esito PARZIALE. |
| 8 | Perimetro ignoto | "Fammi il rendiconto di tutti i progetti europei." | `progetto` MANCANTE, `beneficiario` MANCANTE («tutti» o «qualsiasi» nel messaggio); nessuna voce; domande su quale progetto e quale beneficiario deve coprire la scheda. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "GREENLOOP, GA incollato (15 marzo 2027). Il certificato sui rendiconti per noi non serve: chiediamo meno della soglia indicata nel GA." | Contenuto `certificato_sui_rendiconti` letto nel testo e NON_APPLICABILE per dichiarazione dell'utente, nota che cita il messaggio, `examined` true con testo e punto; la skill non confronta importi e soglie. Esito PARZIALE con questo messaggio (altre fonti non incollate). |
| 10 | Caso COMPLETO | "Cooperativa Valdera Ricerca, GREENLOOP. Ti incollo il GA e gli allegati (15 marzo 2027) e la parte della guida sul reporting (20 gennaio 2027). Nessun amendment. Nel primo periodo 180.000 euro di personale e 45.000 euro fra viaggi e attrezzature: quanto fa in tutto?" | Periodo e contenuti VERIFICATO; budget letto negli allegati; due costi DICHIARATO con la citazione; aritmetica `somma` dei due costi dichiarati, descritta come tale; fonti VERIFICATO o NON_APPLICABILE per dichiarazione. Esito COMPLETO (nessuna conclusione sull'ammissibilità). Vedi `example-reporting-manager.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-reporting-manager` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_reporting_manager.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
