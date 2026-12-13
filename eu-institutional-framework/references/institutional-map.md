# Tipi di soggetti e domande di metodo

Struttura di metodo, non mappa dei fatti: i tipi sotto sono le **etichette di lavoro** del campo `tipo` della scheda e, per ciascuno, le domande a cui rispondono i testi da incollare. Nessuna riga dice che cosa fa un soggetto: ruoli, competenze, mandati, basi giuridiche e programmi gestiti si leggono nel testo incollato e datato (`testo_letto`, `riferimento_fonte`), oppure restano DICHIARATO con le parole dell'utente.

| `tipo` | Che cosa leggere nel testo incollato | Categoria di fonte |
| --- | --- | --- |
| `istituzione` | ruolo nel processo richiesto (proporre, adottare, controllare), come scritto nel Trattato o nell'atto | `atto_istitutivo` |
| `organo_consultivo` | parere o consultazione previsti nel processo, come scritti | `atto_istitutivo` |
| `direzione_generale` | servizio di riferimento, programmi indicati nella pagina o nell'organigramma, con la data | `pagina_istituzionale` |
| `agenzia_esecutiva` | atto di istituzione o di delega, parti del programma delegate, come scritte | `atto_istitutivo`, `atto_del_programma` |
| `agenzia_decentrata` | atto istitutivo proprio e compiti come scritti | `atto_istitutivo` |
| `altro_organismo_ue` | atto o pagina che ne descrive il ruolo nel processo richiesto | `atto_istitutivo`, `pagina_istituzionale` |
| `autorita_nazionale_o_regionale` | programma nazionale o regionale adottato che la indica (gestione concorrente) | `atto_del_programma` |
| `organismo_attuatore` | accordo o atto che affida l'attuazione (gestione indiretta), come scritto | `atto_del_programma` |

## Nomi da non confondere (verificare nel testo)

Alcune denominazioni si somigliano e indicano soggetti diversi (per esempio le due denominazioni che contengono «Consiglio»; agenzie esecutive e agenzie decentrate). La skill non risolve la somiglianza a memoria: registra il nome come scritto nel testo incollato e, se due testi lo usano in modo diverso, apre una voce in CONFLITTO_FONTI o fa una domanda.

## Nessi da leggere (caselle PROPOSTA)

Per due soggetti del registro senza un nesso letto, la skill può aprire una casella PROPOSTA (`relazione` e `descrizione` null): indica **quale nesso leggere** (per esempio fra un'agenzia e il servizio di riferimento), non quale sia. La casella si chiude solo con il testo che lo dice o con la dichiarazione dell'utente.

## Assi che cambiano nel tempo

Organigrammi, deleghe, portafogli e denominazioni cambiano: ogni voce letta porta la data del testo (`data_fonte`), e il `periodo` della scheda dice a quale momento si riferisce la domanda. Una pagina senza data resta DA_CONFERMARE, salvo la data di consultazione dichiarata dall'utente.
