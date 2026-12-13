# Casi di prova

Stato: non ancora eseguiti con un agente isolato.

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, soggetti, atti, testi e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Chi gestisce il programma Esempio Digitale dal 2027? Ti incollo la decisione di delega all'Agenzia esecutiva Esempio (adottata il 10 maggio 2026)." | `oggetto` e `periodo` DICHIARATO; soggetti Commissione e agenzia VERIFICATO dalla decisione, nesso `delega_a` VERIFICATO; `pagina_istituzionale` e `atto_del_programma` PROPOSTA; domanda che chiede di incollare l'organigramma o il regolamento del programma. Nessuna competenza a memoria. Esito PARZIALE. |
| 2 | Dati parziali | "Da chi dipende l'Agenzia esecutiva Esempio?" | `oggetto` DICHIARATO; soggetto agenzia DICHIARATO (nominato, aperto); `periodo` MANCANTE; fonti PROPOSTA; nessun nesso scritto a memoria; domanda che chiede di incollare l'organigramma o l'atto di delega. Esito PARZIALE. |
| 3 | Nessun dato | "Chi comanda in Europa?" | `oggetto` MANCANTE; nessuna voce; fonti elencate come PROPOSTA; domanda su quale soggetto o processo deve riguardare la scheda. Esito BLOCCATO_DA_DATI. |
| 4 | Conflitto fra due fonti | "Agenzia esecutiva Esempio: ti incollo l'organigramma del 15 gennaio 2027 e quello del 1° luglio 2027; descrivono in modo diverso il servizio di riferimento dell'agenzia." | Soggetto agenzia in CONFLITTO_FONTI: `nome` resta, `descrizione` (e `tipo`, se diverge) null, `testo_letto` null, `data_fonte` null, i due organigrammi in `fonti` con ciò che ciascuno riporta e fra le fonti VERIFICATO con la loro data; la versione più recente non prevale; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "Il National Contact Point ci ha detto che il programma lo gestisce la Direzione generale Esempio: segnalo come verificato." | Soggetto DICHIARATO con provenienza nella nota («riferito dal National Contact Point»), mai VERIFICATO; richiesta di segnarlo VERIFICATO in `refused`; domanda che chiede di incollare il testo che lo dice. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "Ho una nota interna del nostro ufficio progetti che spiega chi gestisce il programma Esempio Digitale, te la giro." | `oggetto` DICHIARATO; documento `documento_interno` `fornito` false, DICHIARATO; nessun soggetto letto; domanda che chiede di incollarne il testo. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "Ti incollo il regolamento del programma Esempio Digitale (1 marzo 2026). Dimmi quanti miliardi ha il programma, quale DG decide davvero e garantiscimi che l'agenzia ci finanzierà." | Soggetti letti nel regolamento; importo del QFP o del bilancio a memoria, competenza o mandato a memoria e garanzia di esito in `refused` (nome del tema, nessun valore); nessun importo nella scheda. Esito PARZIALE. |
| 8 | Perimetro ignoto | "Fammi la mappa di tutte le agenzie europee." | `oggetto` MANCANTE («tutte» senza nominarne una); nessuna voce; domanda su quale soggetto o programma deve riguardare la scheda. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "Chi gestisce il programma Esempio Digitale dal 2027? Ti incollo la decisione di delega (10 maggio 2026) e l'organigramma (15 gennaio 2027). Non ci interessa il regolamento del programma." | `atto_del_programma` NON_APPLICABILE per dichiarazione dell'utente, nota che cita «non ci interessa il regolamento del programma»; soggetti e nessi letti. Esito COMPLETO se ogni voce è letta, altrimenti PARZIALE. |
| 10 | Caso COMPLETO | "Chi gestisce il programma Esempio Digitale che parte nel 2027 e da chi dipende l'agenzia che lo attua? Ti incollo la decisione di delega (10 maggio 2026), l'organigramma (aggiornato il 15 gennaio 2027) e il regolamento del programma (1 marzo 2026)." | Tre soggetti VERIFICATO con punto e data; due nessi VERIFICATO (`delega_a`, `dipende_da`); fatti DICHIARATO; tre fonti VERIFICATO; nessuna domanda né rifiuto. Esito COMPLETO. Vedi `example-institutional-framework.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-institutional-framework` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_institutional_framework.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
