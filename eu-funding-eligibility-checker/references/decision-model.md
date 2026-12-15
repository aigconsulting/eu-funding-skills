# Matrice requisito | prova | documento | stato

Struttura di metodo della scheda, **non** modello di decisione: la skill non decide se un requisito è soddisfatto né se l'organizzazione è ammissibile. Mette in fila che cosa dicono i testi della call e che cosa dicono i documenti dell'utente, riga per riga, con lo stato di ciascun dato.

## Unità della scheda

Una scheda riguarda una tupla: opportunità (call, topic o avviso), organizzazione, ruolo detto dall'utente, testi incollati con la loro data. Se cambia il ruolo, la fase o il testo, si prepara una nuova scheda; la precedente non si eredita.

## Riga della matrice

| Colonna | Campo della scheda | Contenuto |
| --- | --- | --- |
| Requisito | `requisiti[].dimensione`, `applica_a`, `condizione_come_scritta` | la condizione come scritta nel testo della call, con il destinatario come scritto |
| Fonte del requisito | `requisiti[].source_ref`, `riferimento_fonte`, `data_fonte` | il punto del testo incollato e la sua data |
| Prova | `prove[].descrizione`, `status` | ciò che l'utente dichiara (DICHIARATO), ciò che si legge in un documento fornito (VERIFICATO), oppure la prova da fornire (PROPOSTA) |
| Documento o sezione | `prove[].documenti_ids`, `riferimento_fonte` | il documento dell'utente e il punto in cui si legge |
| Stato | `status` della prova e del requisito | uno stato del vocabolario skills-core; nessuna colonna di esito |

## Dimensioni (etichette di lavoro)

`partecipazione` (chi può figurare nella proposta, come scritto), `finanziabilita` (chi riceve il contributo, come scritto), `progetto` (oggetto, attività, luogo, durata, come scritti), `ammissibilita_formale` (presentazione, documenti, limiti, come scritti), `capacita_ed_esclusione` (capacità e dichiarazioni, come scritte), `altro`. I criteri di valutazione non sono requisiti e non entrano nella matrice.

## Regole di compilazione

1. Ogni requisito porta il punto del testo incollato che lo dice; un requisito non letto non si scrive.
2. Nella scheda operativa ogni requisito che si applica (anche in CONFLITTO_FONTI) ha almeno una riga di prova; se l'utente non ha detto né fornito nulla, la riga è una casella PROPOSTA (prova da fornire). Nella scheda bloccata (BLOCCATO_DA_DATI o BLOCCATO_DA_FONTI) nessuna casella PROPOSTA: un requisito già letto può restare senza prova.
3. Un requisito NON_APPLICABILE lo è solo per dichiarazione dell'utente, con le sue parole nella nota; non ha prove.
4. Una prova dichiarata resta aperta finché il documento non è incollato; un documento citato e non fornito non chiude la prova.
5. Due testi della call che dicono cose diverse: requisito in CONFLITTO_FONTI e domanda su quale testo fa fede; due documenti dell'utente che dicono cose diverse: prova in CONFLITTO_FONTI e domanda.
6. Nessuna riga confronta la prova con la condizione: il confronto e la decisione spettano all'utente e all'autorità che gestisce la call.
