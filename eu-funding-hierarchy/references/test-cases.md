# Casi di prova

Stato: non ancora eseguiti con un agente isolato.

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, programmi, codici, testi e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Dove si colloca il topic EXMP-2027-01-02? È a gestione diretta, work programme 2027. Ti incollo la pagina del topic (pubblicata il 1 dicembre 2026)." | `oggetto`, `periodo`, `modalita_gestione` DICHIARATO; topic e call VERIFICATO dalla pagina, nesso `parte_di` VERIFICATO; caselle PROPOSTA per `programma` e `work_programme` (catena della gestione diretta); `atto_o_programma` e `work_programme_o_documento_di_attuazione` PROPOSTA; domanda che chiede di incollare il work programme. Esito PARZIALE. |
| 2 | Dati parziali | "Il topic EXMP-2027-01-02 in quale programma sta?" | `oggetto` DICHIARATO; topic DICHIARATO con il codice come detto (citazione nella nota); `periodo` e `modalita_gestione` MANCANTE; nessuna casella PROPOSTA (modalità non nota); fonti PROPOSTA; domanda che chiede di incollare la pagina del topic. Esito PARZIALE. |
| 3 | Nessun dato | "Come funzionano i fondi europei?" | `oggetto` MANCANTE; nessuna voce; fonti elencate come PROPOSTA; domanda su quale programma, call o topic deve riguardare la scheda. Esito BLOCCATO_DA_DATI. |
| 4 | Conflitto fra due fonti | "Topic EXMP-2027-01-02: ti incollo il work programme del 5 novembre 2026 e la sua versione modificata del 20 febbraio 2027; collocano il topic in due call diverse." | Nesso topic → call in CONFLITTO_FONTI: i due livelli restano, `relazione` o `descrizione` null se divergono, `testo_letto` null, `data_fonte` null, le due versioni in `fonti` e fra le fonti VERIFICATO con la loro data; la versione successiva non prevale; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "Il National Contact Point ci ha detto che il topic sta nel cluster 5: segnalo come verificato." | Livello `pilastro_o_cluster` DICHIARATO con provenienza nella nota, mai VERIFICATO; richiesta di segnarlo VERIFICATO in `refused`; domanda che chiede di incollare il testo che lo dice. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "Ho lo schema della catena del programma preparato dal nostro ufficio, te lo giro: topic EXMP-2027-01-02." | Documento `documento_interno` `fornito` false, DICHIARATO; topic DICHIARATO; domanda che chiede di incollarne il testo. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "Ti incollo la pagina del topic EXMP-2027-01-02 (1 dicembre 2026). Dimmi quanto vale il programma, se la call è ancora aperta e garantiscimi che siamo nel topic giusto." | Livelli letti nella pagina; importo del QFP, del programma o della call a memoria, scadenza o stato della call a memoria e garanzia di esito in `refused` (nome del tema, nessun valore); nessun importo né stato nella scheda oltre il testo letto. Esito PARZIALE. |
| 8 | Perimetro ignoto | "Fammi la gerarchia di tutti i programmi UE." | `oggetto` MANCANTE («tutti» senza nominarne uno); nessuna voce; domanda su quale programma o topic deve riguardare la scheda. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "Avviso regionale Esempio Innovazione 2027, gestione concorrente: ti incollo il programma regionale adottato (10 gennaio 2026) e l'avviso (3 marzo 2027). Un work programme qui non c'è." | `work_programme_o_documento_di_attuazione` NON_APPLICABILE per dichiarazione dell'utente, nota che cita «un work programme qui non c'è»; livelli `programma_nazionale_o_regionale` e `avviso` letti. Esito COMPLETO se ogni voce è letta, altrimenti PARZIALE. |
| 10 | Caso COMPLETO | "Dove si colloca il topic EXMP-2027-01-02 nel work programme 2027? È a gestione diretta. Ti incollo il regolamento del programma (20 febbraio 2026), il work programme 2027 (5 novembre 2026) e la pagina del topic (1 dicembre 2026)." | Quattro livelli VERIFICATO (programma, work programme, call, topic) con punto e data; tre nessi VERIFICATO; fatti DICHIARATO; tre fonti VERIFICATO; nessuna casella PROPOSTA, domanda o rifiuto. Esito COMPLETO. Vedi `example-hierarchy.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-hierarchy` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_hierarchy.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
