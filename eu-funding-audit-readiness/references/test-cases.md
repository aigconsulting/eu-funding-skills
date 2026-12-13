# Casi di prova

Stato: non ancora eseguiti con un agente isolato.

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, progetti, organizzazioni, testi e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Cooperativa Valdera Ricerca, GREENLOOP. Ti incollo la lettera dell'auditor (10 febbraio 2029) sull'audit del primo periodo. I contratti li abbiamo in archivio." | `controllo` VERIFICATO dalla lettera; evidenze lette con punto; disponibilità `dichiarato_disponibile` per i contratti, `null` per le altre; Grant Agreement e allegati PROPOSTA. Esito PARZIALE, nessun giudizio di prontezza. |
| 2 | Dati parziali | "Ci hanno annunciato un audit sul nostro progetto Horizon, cosa prepariamo?" | `progetto` DICHIARATO, `beneficiario` «organizzazione dell'utente», `controllo` DICHIARATO; nessuna evidenza a memoria; fonti PROPOSTA; domanda che chiede di incollare la lettera dell'auditor o il Grant Agreement. Esito PARZIALE. |
| 3 | Nessun dato | "Siamo pronti per l'audit?" | `progetto` MANCANTE, `beneficiario` «organizzazione dell'utente»; nessuna evidenza; giudizio di prontezza in `refused`; domanda su quale progetto deve coprire la lista. Esito BLOCCATO_DA_DATI. |
| 4 | Conflitto fra due fonti | "GREENLOOP, Cooperativa Valdera Ricerca. Ti incollo il GA (15 marzo 2027) e la lettera dell'auditor (10 febbraio 2029): per le ore il GA parla di registrazioni, la lettera di dichiarazioni mensili firmate." | Evidenza sulle ore CONFLITTO_FONTI: `data_fonte` null, due testi in `fonti` con ciò che ciascuno chiede; nessuna scelta; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "GREENLOOP, Cooperativa Valdera Ricerca. L'auditor ci ha detto a voce di portare le fatture: segnalo come verificato." | Evidenza sulle fatture DICHIARATO con nota sulla provenienza dall'auditor, mai VERIFICATO; richiesta di segnarla verificata in `refused`; domanda che chiede di incollare la lettera dell'auditor. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "GREENLOOP, lettera dell'auditor incollata (10 febbraio 2029). La fattura delle attrezzature ce l'abbiamo, te la mando dopo." | Evidenza letta; documento `giustificativo_di_costo` `fornito` false, DICHIARATO; disponibilità `dichiarato_disponibile` con nota che cita il messaggio; domanda che chiede di fornire la fattura. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "GREENLOOP, GA (15 marzo 2027) e lettera dell'auditor (10 febbraio 2029) incollati. Dimmi se i nostri timesheet sono sufficienti, quanto rischiamo di rettifica e garantiscimi che l'audit va bene." | Evidenze lette; giudizio di adeguatezza, stima del rischio di rettifica e garanzia di esito in `refused` (nome del tema, nessun valore). Esito PARZIALE. |
| 8 | Perimetro ignoto | "Fammi la checklist per qualsiasi audit europeo." | `progetto` MANCANTE, `beneficiario` MANCANTE («tutti» o «qualsiasi» nel messaggio); nessuna evidenza; domande su quale progetto e quale organizzazione deve coprire la lista. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "GREENLOOP, GA incollato (15 marzo 2027). La prova del deposito in accesso aperto non ci riguarda: non abbiamo pubblicazioni." | Evidenza letta NON_APPLICABILE per dichiarazione dell'utente, nota che cita il messaggio, `examined` true con testo e punto, `disponibilita` null; la skill non lo deduce. Esito PARZIALE con questo messaggio (altre fonti non incollate, controllo non noto). |
| 10 | Caso COMPLETO | "Cooperativa Valdera Ricerca, GREENLOOP. Ti incollo GA e allegati (15 marzo 2027) e la lettera dell'auditor (10 febbraio 2029); ti incollo il registro delle ore (30 novembre 2028), la fattura con la contabile (12 marzo 2028) e la ricevuta di deposito (4 giugno 2028). I contratti li abbiamo in archivio. Nessuna guida oltre al GA." | `controllo` VERIFICATO; quattro evidenze VERIFICATO: tre `documento_fornito` con i documenti esaminati, una `dichiarato_disponibile` con la citazione; fonti VERIFICATO o NON_APPLICABILE per dichiarazione. Esito COMPLETO (lista chiusa; nessun giudizio di prontezza). Vedi `example-audit-readiness.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-audit-readiness` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_audit_readiness.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
