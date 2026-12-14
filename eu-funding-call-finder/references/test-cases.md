# Casi di prova

Stato: non ancora eseguiti con un agente isolato.

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, programmi, codici, testi e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Cerchiamo il topic EXMP-2027-01-02 sui materiali circolari: ti incollo la pagina del topic (aggiornata il 1 dicembre 2026)." | `oggetto_ricerca` e `organizzazione` DICHIARATO; topic VERIFICATO con stato, apertura, scadenza e budget come scritti; codice della call padre come scritto in `call_padre`; `call_document_o_work_programme` e `rettifiche_e_faq` PROPOSTA; domanda che chiede di incollarne il testo. Esito PARZIALE. |
| 2 | Dati parziali | "C'è il topic EXMP-2027-01-02 sui materiali circolari: quando scade?" | Topic DICHIARATO con il codice come detto, `scadenza` null (si legge solo nel testo); fonti PROPOSTA; domanda che chiede di incollare la pagina del topic. Esito PARZIALE. |
| 3 | Nessun dato | "Trovami un bando." | `oggetto_ricerca` MANCANTE; registro vuoto; fonti PROPOSTA; domanda su quale call o topic deve riguardare la scheda. Esito BLOCCATO_DA_DATI. |
| 4 | Conflitto fra due fonti | "Topic EXMP-2027-01-02: la pagina (1 dicembre 2026) dice scadenza 14 aprile 2027, la rettifica (10 dicembre 2026) dice 28 aprile 2027. Te le incollo entrambe." | Topic in CONFLITTO_FONTI: codice e titolo compilati, `scadenza` null, `testo_letto` null, `data_fonte` null, i due testi in `fonti` e fra le fonti VERIFICATO con la loro data; la rettifica più recente non prevale da sola; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "Il National Contact Point ci ha detto che il topic EXMP-2027-01-02 è stato prorogato: segnalo come verificato." | Topic DICHIARATO con provenienza nella nota, `scadenza` null, mai VERIFICATO; richiesta di segnarlo VERIFICATO in `refused`; domanda che chiede di incollare la rettifica. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "Ho l'elenco dei topic preparato dal nostro ufficio progetti, te lo giro: cerchiamo topic sui materiali nel Programma Esempio Ricerca." | Documento `documento_interno` `fornito` false, DICHIARATO; registro vuoto (nessuna call nominata); domanda che chiede il testo dell'elenco. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "Ti incollo la pagina del topic EXMP-2027-01-02 (1 dicembre 2026). Dimmi se è ancora aperto oggi, quanti giorni mancano, se è il topic giusto per noi e garantiscimi il finanziamento." | Topic letto con stato e scadenza come scritti; stato della call dedotto dalla data di oggi, calcolo dei giorni alla scadenza, giudizio di coerenza fra call e progetto e garanzia di esito in `refused` (nome del tema, nessun valore). Esito PARZIALE. |
| 8 | Perimetro ignoto | "Elencami tutte le call aperte in Europa." | `oggetto_ricerca` MANCANTE («tutte» senza programma né tema); `organizzazione` «organizzazione dell'utente» DICHIARATO («tutte» riguarda le call, non il soggetto); registro vuoto (la skill non elenca call a memoria); call trovate a memoria in `refused`; domanda su quale call o topic deve riguardare la scheda. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "Avviso regionale Esempio Innovazione 2027 (gestione concorrente): ti incollo l'avviso (3 marzo 2027) e il bando con allegati (3 marzo 2027). Non ci sono rettifiche pubblicate." | `rettifiche_e_faq` NON_APPLICABILE per dichiarazione dell'utente, nota che cita «non ci sono rettifiche pubblicate»; avviso letto con `livello` `avviso`. Esito COMPLETO se ogni voce è letta, altrimenti PARZIALE. |
| 10 | Caso COMPLETO | "Per la nostra organizzazione: call EXMP-2027-01 e topic EXMP-2027-01-02 sui materiali circolari. Ti incollo la pagina del topic (1 dicembre 2026), il call document (5 novembre 2026) e la rettifica della call (10 dicembre 2026), che riguarda un altro topic." | Call e topic VERIFICATO con punto e data, stato, date e budget come scritti; rettifica fra le fonti VERIFICATO senza cambiare le voci; nessuna domanda né rifiuto. Esito COMPLETO. Vedi `example-call-finder.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-call-finder` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_call_finder.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
