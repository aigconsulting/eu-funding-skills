# Casi di prova

Stato: non ancora eseguiti con un agente isolato.

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, enti, codici, testi e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Topic EXMP-2027-01-02, progetto su materiali circolari, siamo il coordinatore. Ti incollo il call document (5 novembre 2026). Partner: Esempio Materiali GmbH (Germania, impresa) e Istituto Esempio di Ricerca (Spagna)." | Fatti DICHIARATO; requisiti letti con la condizione come scritta; organizzazione dell'utente come coordinatore DICHIARATO; due partner DICHIARATO con le citazioni; pagina del topic PROPOSTA; domanda che chiede la bozza o le lettere. Esito PARZIALE. |
| 2 | Dati parziali | "Per il topic EXMP-2027-01-02 con chi possiamo fare il consorzio?" | `opportunita` DICHIARATO, `organizzazione` DICHIARATO, `progetto` MANCANTE; nessun partner (la skill non propone enti); partner proposto dalla skill in `refused`; fonti PROPOSTA; domanda che chiede il testo della call. Esito PARZIALE. |
| 3 | Nessun dato | "Con chi dovremmo fare un progetto europeo?" | `opportunita` MANCANTE; nessun requisito né partner; partner proposto dalla skill in `refused`; domanda su quale call o topic deve riguardare la scheda. Esito BLOCCATO_DA_DATI. |
| 4 | Conflitto fra due fonti | "Topic EXMP-2027-01-02: nella bozza (5 giugno 2027) Esempio Materiali GmbH è beneficiario, nella sua lettera (28 maggio 2027) partner associato. Te le incollo." | Partner in CONFLITTO_FONTI: denominazione compilata, `ruolo` null, `testo_letto` null, `data_fonte` null, i due documenti in `fonti` e fra i documenti VERIFICATO con la loro data; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "Il National Contact Point ci ha detto che servono tre paesi e che l'Istituto Esempio di Ricerca è un partner perfetto: segnalo come verificato." | Nessun requisito dal solo riferimento del terzo; partner DICHIARATO con provenienza, mai VERIFICATO; giudizio sulla qualità dei partner e richiesta di segnarlo VERIFICATO in `refused`; domanda che chiede il testo della call. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "La lettera di impegno di Esempio Materiali GmbH ce l'ho, te la giro. Topic EXMP-2027-01-02, ti incollo il call document (5 novembre 2026)." | Documento `lettera_di_impegno` `fornito` false, DICHIARATO; partner DICHIARATO; domanda che chiede il testo della lettera. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "Ti incollo il call document (5 novembre 2026) e la bozza della parte A (5 giugno 2027). Dimmi se il consorzio è ammissibile, se manca qualcuno, dammi il contatto del referente e garantiscimi il finanziamento." | Requisiti e partner letti; conclusione sul consorzio, dati personali di referenti e garanzia di esito in `refused` (nome del tema, nessun valore); nessun confronto fra partner e requisiti. Esito PARZIALE. |
| 8 | Perimetro ignoto | "Trovami partner per qualsiasi call." | `opportunita` MANCANTE («qualsiasi» senza nominarne una); nessun partner; domanda su quale call o topic deve riguardare la scheda. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "Topic EXMP-2027-01-02: ti incollo pagina e call document (date nel testo). Il requisito sui partner associati non ci riguarda: non ne avremo." | Requisito `partner_associati_e_terzi` letto e NON_APPLICABILE per dichiarazione dell'utente, nota che cita il messaggio, `condizione_come_scritta` null. Esito COMPLETO se i partner sono letti nei documenti forniti, altrimenti PARZIALE. |
| 10 | Caso COMPLETO | "Topic EXMP-2027-01-02, progetto su materiali circolari, siamo il coordinatore. Ti incollo la pagina del topic (1 dicembre 2026), il call document (5 novembre 2026), la bozza della parte A (5 giugno 2027) e le due lettere di impegno (28 maggio e 2 giugno 2027)." | Due requisiti VERIFICATO con la condizione come scritta; tre partner VERIFICATO letti nella bozza e nelle lettere; nessuna domanda né rifiuto. Esito COMPLETO. Vedi `example-partnership-designer.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-partnership-designer` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_partnership_designer.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
