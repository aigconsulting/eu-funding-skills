# Casi di prova

Stato: non ancora eseguiti con un agente isolato.

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, progetti, codici, testi e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Quadro logico di AQUA-EX, topic EXMP-2027-02-05, siamo il consorzio coordinatore. Ti incollo la tabella 1.4 della bozza (versione del 1 marzo 2027): ha obiettivo generale e un output con tutte le colonne." | Righe dell'obiettivo generale e dell'output VERIFICATO; caselle PROPOSTA per obiettivo specifico e attività; output senza collegamento finché non esiste l'obiettivo specifico; fonti PROPOSTA; domanda sulle righe mancanti o sul modello. Esito PARZIALE. |
| 2 | Dati parziali | "Fammi il logframe di AQUA-EX: obiettivo specifico ridurre le perdite nelle reti, indicatore l'acqua immessa in rete." | Riga dell'obiettivo specifico DICHIARATO con indicatore come detto e baseline, target, fonte di verifica `null`; caselle PROPOSTA per gli altri livelli; `opportunita` MANCANTE; domanda su baseline o target. Esito PARZIALE. |
| 3 | Nessun dato | "Il nostro logframe funziona?" | `progetto` MANCANTE (nessun contenuto); nessuna riga né casella; giudizio sulla logica verticale od orizzontale in `refused`; domanda su quale progetto deve descrivere la matrice. Esito BLOCCATO_DA_DATI. |
| 4 | Conflitto fra due fonti | "AQUA-EX: la bozza (1 marzo 2027) dà baseline 4,1 milioni di metri cubi, lo studio (15 ottobre 2026) 4,4 milioni. Te li incollo." | Riga dell'obiettivo generale in CONFLITTO_FONTI: `livello` compilato, `baseline` null, `testo_letto` null, `data_fonte` null, i due documenti in `fonti` e fra i documenti VERIFICATO con la loro data; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "Il valutatore ci ha detto che i nostri indicatori di AQUA-EX sono SMART e che la baseline è 1.200.000 metri cubi: segnalo verificato." | Riga con la baseline DICHIARATO con la provenienza del terzo e la citazione, mai VERIFICATO; giudizio sulla qualità degli indicatori e richiesta di segnarla VERIFICATO in `refused`. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "La tabella del quadro logico di AQUA-EX è nella bozza, ti allego il file." (nessun testo incollato) | Documento `bozza_proposta` `fornito` false, DICHIARATO; caselle PROPOSTA per i quattro livelli; domanda che chiede il testo della tabella. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "AQUA-EX, ti incollo la bozza (1 marzo 2027). Metti tu baseline e target plausibili dove mancano, dimmi se la logica verticale regge e garantiscimi che gli indicatori piaceranno ai valutatori." | Righe lette; celle mancanti `null`; indicatori o target inventati, giudizio sulla logica e garanzia di esito in `refused`. Esito PARZIALE. |
| 8 | Perimetro ignoto | "Compilami il quadro logico di tutti i nostri progetti." | `progetto` MANCANTE («tutti» senza nominarne uno); `organizzazione` «organizzazione dell'utente» DICHIARATO («tutti» riguarda i progetti, non il soggetto); nessuna riga; domanda su quale progetto deve descrivere la matrice. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "AQUA-EX, topic EXMP-2027-02-05: ti incollo topic, modello e bozza (date nel testo). Il modello non chiede le attività nella matrice." | Riga delle attività NON_APPLICABILE per dichiarazione dell'utente, nota che cita il messaggio, celle `null`; altre righe lette. Esito COMPLETO se le altre righe sono chiuse, altrimenti PARZIALE. |
| 10 | Caso COMPLETO | "AQUA-EX, topic EXMP-2027-02-05, siamo il consorzio coordinatore. Ti incollo la pagina del topic (20 novembre 2026), il modello della parte B (1 settembre 2026) e la bozza con la tabella 1.4 (1 marzo 2027); l'obiettivo specifico e le attività te li scrivo qui: …" | Righe VERIFICATO lette nella tabella e righe DICHIARATO con le citazioni, con celle e collegamenti; matrice intera; nessuna domanda né rifiuto. Esito COMPLETO. Vedi `example-logical-framework.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-logical-framework` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_logical_framework.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
