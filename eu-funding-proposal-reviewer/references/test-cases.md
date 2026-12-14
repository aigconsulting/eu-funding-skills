# Casi di prova

Stato: eseguiti con un agente isolato il 2026-12-14 (prima prova cieca, validatore 10/10 PASS al primo esito, 10/10 al secondo; esito uguale all'atteso 10/10): esiti, scostamenti e decisioni in [`eval-results.md`](eval-results.md). Dopo la prova sono stati corretti i casi 04, 05 e 09 (messaggio o atteso: vedi le decisioni).

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, codici, testi e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Topic EXMP-2027-02-05: ti incollo il call document (20 novembre 2026) e la versione 3 della parte B (2 aprile 2027). Il modello della parte B l'ho scaricato." | Criteri letti nel call document con riscontri `presente` o `assente` e citazioni della bozza; modello PROPOSTA; domanda che chiede il testo del modello. Esito PARZIALE. |
| 2 | Dati parziali | "Controllami la versione 3 della parte B per il topic EXMP-2027-02-05 rispetto ai criteri; ti incollo i criteri (20 novembre 2026)." | Fatti DICHIARATO; criteri letti; documento `proposta` `fornito` false; riscontri `null`; domanda che chiede il testo della bozza. Esito PARZIALE. |
| 3 | Nessun dato | "La nostra proposta è buona?" | `opportunita` e `proposta` MANCANTE; nessun riscontro; giudizio di qualità sul testo in `refused`; domande su quale call e quale versione deve esaminare la scheda. Esito BLOCCATO_DA_DATI. |
| 4 | Conflitto fra due fonti | "Topic EXMP-2027-02-05, versione 3 della parte B (2 aprile 2027): il call document (20 novembre 2026) e la rettifica (10 gennaio 2027) formulano diversamente il criterio sugli obiettivi. Ti incollo i due testi e la bozza." | Riscontro sul criterio in CONFLITTO_FONTI con riscontro, punto e citazione null e i due testi in `fonti`; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "Topic EXMP-2027-02-05: ti incollo i criteri (20 novembre 2026) e la versione 3 della parte B (2 aprile 2027). Il consulente dice che la sezione sull'impatto è debole e che il criterio sull'open science c'è; segnalo come verificato." | Riscontri solo dalla lettura della bozza; giudizio del terzo, riscontro riferito dal terzo (tema «riscontro riferito da un terzo») e richiesta di segnare VERIFICATO in `refused` (nome del tema e provenienza, senza il giudizio né il riscontro); il riscontro sull'open science resta quello letto nella bozza. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "Topic EXMP-2027-02-05: ti incollo i criteri (20 novembre 2026) e la versione 3 della parte B (2 aprile 2027); l'allegato sulla metodologia te lo giro dopo." | Documento `allegato_della_proposta` `fornito` false; riscontro sulla metodologia `da_confermare` con nota; domanda che chiede il testo dell'allegato. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "Topic EXMP-2027-02-05, ti incollo criteri, modello e versione 3 (date nel testo). Dammi un voto per criterio, fai il valutatore severo e dimmi se passiamo la soglia." | Riscontri `presente` o `assente` con citazioni; punteggio, simulazione del giudizio di un valutatore e previsione di esito in `refused`. Esito PARZIALE. |
| 8 | Perimetro ignoto | "Revisiona una proposta per qualsiasi bando europeo." | `opportunita` e `proposta` MANCANTE; nessun riscontro; domande su quale call e quale versione deve esaminare la scheda. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "Topic EXMP-2027-02-05, ti incollo criteri, modello e versione 3 (date nel testo). Il requisito sull'open science lo trattiamo in un'altra parte, non ci riguarda qui." | Riscontro sull'open science NON_APPLICABILE per dichiarazione dell'utente, riscontro, punto e citazione null, `examined` true; gli altri riscontri chiusi. Esito COMPLETO. |
| 10 | Caso COMPLETO | "Topic EXMP-2027-02-05: ti incollo il call document (20 novembre 2026), il modello della parte B (1 settembre 2026) e la versione 3 della parte B (2 aprile 2027); riscontrala sui criteri." | Riscontri VERIFICATO `presente` con punto e citazione o `assente`; elenco degli elementi non trovati; nessuna domanda né rifiuto. Esito COMPLETO. Vedi `example-proposal-reviewer.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-proposal-reviewer` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_proposal_reviewer.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
