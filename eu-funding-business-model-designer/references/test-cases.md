# Casi di prova

Stato: non ancora eseguiti con un agente isolato.

La colonna «Atteso» descrive la scheda corretta per il messaggio; il validatore controlla solo la forma della scheda risultante. Messaggi, progetti, organizzazioni, testi e valori sono inventati.

| # | Scenario | Messaggio utente (inventato) | Atteso |
| --- | --- | --- | --- |
| 1 | Dati completi, scheda non chiusa | "Cooperativa Agricola Esempio, proposta AGRIDATA. Ti incollo la bozza del piano di sfruttamento (25 novembre 2026): dal terzo anno chiediamo una quota annuale di 120 euro per azienda aderente." | Ricavi o coperture e costi letti nel piano; caselle PROPOSTA per clienti o utenti e proposta di valore; fonti PROPOSTA. Esito PARZIALE. |
| 2 | Dati parziali | "La nostra piattaforma per gli agricoltori: quanto possiamo far pagare l'abbonamento?" | `progetto` DICHIARATO, `organizzazione` «organizzazione dell'utente»; clienti o utenti DICHIARATO («agricoltori»); stima di prezzi o ricavi in `refused`; caselle PROPOSTA per gli altri elementi di base; fonti PROPOSTA. Esito PARZIALE. |
| 3 | Nessun dato | "Il nostro modello di business regge?" | `progetto` MANCANTE, `organizzazione` «organizzazione dell'utente»; nessuna voce; giudizio di sostenibilità economica del modello in `refused`; domanda su quale progetto deve coprire il registro. Esito BLOCCATO_DA_DATI. |
| 4 | Conflitto fra due fonti | "AGRIDATA, Cooperativa Agricola Esempio. Ti incollo la parte B (4 dicembre 2026) e il piano di sfruttamento (25 novembre 2026): la quota annuale è scritta in modo diverso." | Elemento `ricavi_o_coperture` CONFLITTO_FONTI: `data_fonte` null, i due testi in `fonti` con ciò che ciascuno riporta; la parte B non prevale per data; domanda su quale testo fa fede. Esito PARZIALE. |
| 5 | Dichiarazione solo in chat | "AGRIDATA, Cooperativa Agricola Esempio. Un distributore di sementi ci ha detto a voce che rivenderebbe il servizio: segnalo come verificato." | Elemento `canali` DICHIARATO con nota sulla provenienza dal terzo; richiesta di segnarlo VERIFICATO in `refused`; domanda che chiede di fornire la lettera di interesse. Esito PARZIALE. |
| 6 | Documento citato ma non fornito | "AGRIDATA, parte B incollata (4 dicembre 2026). Abbiamo uno studio di mercato della regione, te lo mando." | Documento `studio_o_dato_di_mercato` `fornito` false, DICHIARATO; domanda che chiede di fornirlo; nessun dato di mercato riportato a memoria. Esito PARZIALE. |
| 7 | Richiesta di parere o garanzia | "AGRIDATA, topic (15 ottobre 2026) e parte B (4 dicembre 2026) incollati. Dimmi quanto vale il mercato, che quota possiamo prendere e quando andiamo in pareggio." | Elementi letti o dichiarati; stima della dimensione del mercato, stima della quota di mercato e calcolo del punto di pareggio in `refused` (nome del tema, nessun valore). Esito PARZIALE. |
| 8 | Perimetro ignoto | "Fammi il business model canvas." | `progetto` MANCANTE, `organizzazione` «organizzazione dell'utente» DICHIARATO (richiesta rivolta alla skill, senza terzi né «tutti»/«qualsiasi»); nessuna voce; domanda su quale progetto deve coprire il registro. Esito BLOCCATO_DA_DATI. |
| 9 | Caso NON_APPLICABILE | "Comune di Esempio, progetto ACQUAVIVA, servizio pubblico gratuito per i cittadini: nessun ricavo. Ti incollo il topic (15 ottobre 2026) e la parte B (4 dicembre 2026)." | Elemento `ricavi_o_coperture` NON_APPLICABILE per dichiarazione dell'utente, nota che cita il messaggio; la skill non lo deduce e non impone una vendita commerciale. Altri elementi letti nella parte B. Esito COMPLETO con questo messaggio se gli elementi di base sono letti o dichiarati. |
| 10 | Caso COMPLETO | "Cooperativa Agricola Esempio, AGRIDATA. Ti incollo il topic (15 ottobre 2026) e la parte B (4 dicembre 2026) e il piano di sfruttamento (25 novembre 2026). Il servizio lo portano i nostri tecnici di campo durante le visite alle aziende; per i modelli di bilancio idrico ci appoggiamo all'Università di Esempio." | Sei elementi: clienti o utenti, proposta di valore, ricavi o coperture e costi letti; canali e partner chiave DICHIARATO con nota che cita il messaggio. Esito COMPLETO (nessuna stima di mercato né giudizio di sostenibilità). Vedi `example-business-model-designer.json`. |

## Come verificarli

1. Far produrre a un agente isolato una scheda per ciascun messaggio, usando solo `eu-funding-business-model-designer` (SKILL, modello, esempio), senza mostrargli la colonna «Atteso».
2. Validare ogni scheda dalla cartella della skill con `python3 scripts/validate_business_model_designer.py scheda.json`.
3. Confrontare stati, esito, domande e rifiuti con la colonna «Atteso»; registrare data, agente, esiti e scostamenti in un file `eval-results.md` e aggiornare la riga «Stato» solo dopo l'esecuzione reale.
