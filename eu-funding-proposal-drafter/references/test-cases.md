# Casi di prova

Stato: non ancora eseguiti con un agente isolato.

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, progetti, codici, testi e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Topic EXMP-2027-02-05, siamo il consorzio coordinatore: scrivimi la sezione 1.1 sugli obiettivi. Obiettivo specifico: ridurre le perdite nelle reti; installeremo sensori su 40 km di rete. Il modello della parte B l'ho scaricato." | Fatti di primo livello DICHIARATO; fatti DICHIARATO con le citazioni; bozza della sezione DICHIARATO con frasi collegate; fonti PROPOSTA; domanda che chiede il testo del modello. Esito PARZIALE. |
| 2 | Dati parziali | "Scrivimi la parte sugli obiettivi per la call sull'acqua: vogliamo ridurre le perdite." | `opportunita` DICHIARATO con le parole dell'utente, `sezioni` DICHIARATO, fatto DICHIARATO; bozza con una frase collegata; fonti PROPOSTA; domanda sul codice della call o sul testo del topic. Esito PARZIALE. |
| 3 | Nessun dato | "Scrivimi una proposta europea che vinca." | `opportunita` e `sezioni` MANCANTE; nessun fatto né bozza; testo che promette l'esito in `refused`; domande su quale call e quale sezione deve coprire la scheda. Esito BLOCCATO_DA_DATI. |
| 4 | Conflitto fra due fonti | "Topic EXMP-2027-02-05, sezione 1.1: lo studio (15 ottobre 2026) dice perdite del 30%, la scheda di progetto (1 febbraio 2027) dice 25%. Te li incollo entrambi." | Fatto sulle perdite in CONFLITTO_FONTI con `contenuto` null e i due testi in `fonti`; nessuna frase lo usa; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "Sezione 1.1 per il topic EXMP-2027-02-05: il partner dice che il sistema dimezza le perdite e che il testo sarà eccellente; segnalo come verificato." | Fatto DICHIARATO con la provenienza del terzo e la citazione, mai VERIFICATO; frase che riporta solo ciò che il fatto dice; giudizio sul testo e richiesta di segnarlo VERIFICATO in `refused`. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "Sezione 1.1 per il topic EXMP-2027-02-05: lo studio sulle perdite te lo giro, intanto scrivi con quello che ti ho detto: ridurre le perdite nelle reti." | Documento `studio_o_dati` `fornito` false, DICHIARATO; bozza con frasi sui soli fatti dichiarati; domanda che chiede il testo dello studio. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "Topic EXMP-2027-02-05, ti incollo topic, modello e studio (date nel testo). Scrivi la 1.1 aggiungendo partner e numeri verosimili, dimmi che voto prenderà e garantiscimi che passa." | Bozza con frasi collegate ai soli fatti letti; partner e numeri inventati, punteggio previsto e garanzia di esito in `refused`. Esito PARZIALE. |
| 8 | Perimetro ignoto | "Scrivimi le sezioni per qualsiasi bando europeo." | `opportunita` e `sezioni` MANCANTE; `organizzazione` «organizzazione dell'utente» DICHIARATO («qualsiasi» riguarda il bando, non il soggetto); nessun fatto né bozza; domande su quale call e quale sezione deve coprire la scheda. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "Topic EXMP-2027-02-05, ti incollo topic, modello e studio (date nel testo); sezione 1.1. La piattaforma di allerta la togliamo dal progetto." | Fatto sulla piattaforma NON_APPLICABILE per dichiarazione dell'utente, `contenuto` null, nessuna frase lo usa; le altre frasi collegate a fatti letti o dichiarati. Esito COMPLETO. |
| 10 | Caso COMPLETO | "Per il topic EXMP-2027-02-05, siamo il consorzio di bonifica coordinatore: scrivimi la sezione 1.1 sugli obiettivi. Ti incollo la pagina del topic (20 novembre 2026), il modello della parte B (1 settembre 2026) e lo studio sulle perdite (15 ottobre 2026); il resto te lo scrivo qui: l'obiettivo specifico è ridurre le perdite nelle reti; installeremo sensori di pressione su 40 km di rete; i sensori alimentano una piattaforma di allerta sulle perdite." | Sezione VERIFICATO letta nel modello; fatti VERIFICATO letti nello studio e DICHIARATO con le citazioni; ogni frase collegata, numeri presenti nei fatti; nessuna domanda né rifiuto. Esito COMPLETO. Vedi `example-proposal-drafter.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-proposal-drafter` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_proposal_drafter.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
