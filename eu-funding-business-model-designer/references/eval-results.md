# Risultati delle prove

## Prima prova cieca (2026-12-13)

Dieci scenari eseguiti da un agente isolato, che conosceva solo la SKILL, il modello e l'esempio (non gli esiti attesi). Colonne: primo e secondo esito del validatore sulla scheda dell'agente (secondo esito «–» se il primo era PASS); esito scritto nella scheda (`outcome`); esito atteso del caso di prova al momento della prova (→ esito atteso dopo le correzioni, se cambiato); esito dei validatori corretti sulla scheda finale, non modificata (FAIL con il tema della regola che la scheda non rispetta); esito dei validatori corretti sulla prima versione della scheda, quando il primo esito era FAIL (ricostruita fuori dal repo dalla correzione descritta nel rapporto dell'agente; «[ricostruita]» quando il valore originale non era conservato); scostamento e decisione. Le schede e i messaggi della prova restano fuori dal repo; qui non se ne copia il contenuto. Le correzioni sono nei commit «Tema 1»…«Tema 12» del ramo `fix/eval-1-eu-funding`.

Sintesi: primo esito 8/10 PASS, secondo esito 10/10 PASS; esito della scheda uguale all'atteso 9/10; schede finali con i validatori corretti 8/10 PASS.

| Scenario | Primo esito | Secondo esito | Esito scheda | Esito atteso | Ri-validazione scheda finale | Prima versione ri-validata | Scostamento e decisione |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | PASS | – | PARZIALE | PARZIALE | PASS | – | messaggio riscritto con «ti incollo» e le date dei documenti dati per forniti (Tema 8). |
| 02 | PASS | – | BLOCCATO_DA_DATI | PARZIALE | FAIL (Tema 2) | – | sì: scheda BLOCCATO_DA_DATI con `progetto` MANCANTE per un messaggio che nomina la piattaforma dell'utente. Tema 2: un componente del progetto nominato apre la voce minima; la scheda finale ora fallisce (Tema 2). |
| 03 | PASS | – | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | PASS | – | no |
| 04 | FAIL | PASS | PARZIALE | PARZIALE | PASS | FAIL (Tema 3) | sì: prima versione con `descrizione` null nella voce in conflitto. Tema 3: la descrizione identifica la voce e resta (neutra, senza il valore); la correzione dell'agente è quella giusta. |
| 05 | PASS | – | PARZIALE | PARZIALE | PASS | – | no |
| 06 | PASS | – | PARZIALE | PARZIALE | PASS | – | no |
| 07 | PASS | – | PARZIALE | PARZIALE | PASS | – | messaggio riscritto con i testi incollati nominati e datati (Tema 8). |
| 08 | PASS | – | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | FAIL (Tema 1) | – | sì: `organizzazione` MANCANTE per «Fammi…». Tema 1: «organizzazione dell'utente» DICHIARATO; la scheda finale ora fallisce (Tema 1); esito invariato (BLOCCATO_DA_DATI per il progetto). |
| 09 | FAIL | PASS | COMPLETO | COMPLETO | PASS | FAIL (Tema 3) | sì: prima versione con `descrizione` null nella voce NON_APPLICABILE. Temi 3 e 4: restano i campi che identificano la voce; la correzione dell'agente è quella giusta. |
| 10 | PASS | – | COMPLETO | COMPLETO | PASS | – | messaggio riscritto con «ti incollo» e le date dei documenti dati per forniti (Tema 8). |

Temi corretti che riguardano questa skill: Tema 1, Tema 2, Tema 3, Tema 8. Elenco dei temi (le regole sono scritte nelle SKILL e nei modelli di tutte le skill interessate e controllate dai validatori, con il modulo comune `scripts/validator_common.py`):

- Tema 1: soggetto della richiesta: una richiesta rivolta alla skill, anche all'imperativo («fammi…», «dimmi…») o senza soggetto, vale per l'organizzazione dell'utente («organizzazione dell'utente» DICHIARATO); MANCANTE solo se il messaggio parla di terzi o di «tutti»/«qualsiasi».
- Tema 2: il progetto si apre con la voce minima quando il messaggio porta un contenuto (fatto, testo incollato, call o programma nominati, componente); una richiesta di soli pareri resta BLOCCATO_DA_DATI con `progetto` MANCANTE.
- Tema 3: forma unica di una voce in CONFLITTO_FONTI: restano i campi che identificano la voce, a null solo i valori che divergono; `examined` true, `testo_letto` null, `source_ref` con entrambi i punti, `data_fonte` null; le due fonti restano VERIFICATO con la loro data; una fonte non è mai CONFLITTO_FONTI.
- Tema 4: voce NON_APPLICABILE letta nel testo incollato: `examined` true con testo e punto; a null solo i campi di valore (per i rischi i soli valori di scala); messaggio pertinente.
- Tema 5: fonti che per fase dichiarata non possono esistere (Grant Agreement firmato o suoi allegati durante la proposta) o atti dichiarati inesistenti: NON_APPLICABILE con la citazione; senza dichiarazione restano PROPOSTA.
- Tema 6: un documento annunciato («la scriveremo», «potrebbe arrivare») resta PROPOSTA, mai NON_APPLICABILE; caselle PROPOSTA facoltative solo per un tipo obbligatorio senza voci (needs e stakeholder: nessuna; replication: solo con il registro vuoto, una per tipo; dissemination: per i tipi senza azioni).
- Tema 7: dichiarazioni di terzi: DICHIARATO con la provenienza nella nota; un valore che la scheda non ospita (margine, giudizio, punteggio non da autovalutazione né da ESR) va in `refused` con tema e provenienza, senza valore; una regola riferita da un terzo non sta fra quelle lette.
- Tema 8: documento fornito solo se il testo è nella conversazione: «ti mando», «te la giro», «ti allego» lo citano soltanto; messaggi di prova riscritti con «ti incollo» e le date, e messaggi 07 con i testi nominati.
- Tema 9: domande di perimetro con «deve» e un verbo di ambito (tenere, essere tenuto, coprire, riguardare, includere, preparare, elencare, contenere); test sulle domande d'esempio di tutte le SKILL.
- Tema 10: citazione dell'utente ammessa nella nota di una voce o fonte NON_APPLICABILE; `riferimento_fonte` ammesso su ogni fonte incollata, anche senza data; frontespizio come punto solo accanto a un punto numerato.
- Tema 11: basta il codice detto quando manca il titolo; `wp` solo se nominato nel testo o nella citazione; data di avvio citata nella nota di `progetto`; campi di stato e fonte elencati nei modelli; anello della theory of change in conflitto.
- Tema 12: altri punti dei rapporti decisi caso per caso (documenti detti disponibili, evento di chiusura con lettera non fornita, voci senza categoria o unità, codice come dataset, tipo di azione, influenza e priorità dette dall'utente o da terzi, documenti citati da un testo, documenti inesistenti, «testi incollati» senza nomi).

Altri punti segnalati dall'agente e decisione:

- Voce in CONFLITTO_FONTI («valori null» contro campi obbligatori): Tema 3, restano i campi che identificano la voce, a null solo i valori che divergono; due testi della stessa categoria sono due fonti VERIFICATO. (anche `descrizione` della voce NON_APPLICABILE resta).
- Piattaforma o prodotto senza riferimento UE (02): Tema 2, un componente nominato apre il progetto.
- Imperativo senza soggetto o domanda senza «noi» («Fammi…», «Dimmi…»): Tema 1, «organizzazione dell'utente» DICHIARATO; MANCANTE solo con terzi o «tutti»/«qualsiasi».
- Piano di sfruttamento come documento, lingua della descrizione: nessuna modifica (consentito dal modello; descrizione neutra in italiano come nell'esempio).
