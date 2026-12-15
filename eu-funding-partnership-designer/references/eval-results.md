# Risultati delle prove

## Prima prova cieca (2026-12-14)

Dieci scenari eseguiti da un agente isolato, che conosceva solo la SKILL, il modello e l'esempio (non gli esiti attesi). Colonne: primo e secondo esito del validatore sulla scheda dell'agente (secondo esito «–» se il primo era PASS); esito scritto nella scheda (`outcome`); esito atteso del caso di prova al momento della prova (→ esito atteso dopo le correzioni, se cambiato); esito dei validatori corretti sulla scheda finale, non modificata (FAIL con il tema della regola che la scheda non rispetta); esito dei validatori corretti sulla prima versione della scheda, quando il primo esito era FAIL (ricostruita fuori dal repo dal generatore dell'agente o dalla correzione descritta nel suo rapporto; «[ricostruita]» quando il valore originale non era conservato); scostamento e decisione. Le schede e i messaggi della prova restano fuori dal repo; qui non se ne copia il contenuto. Le correzioni sono nei commit «Tema 1»…«Tema 12» del ramo `fix/eval-2-eu-funding`.

Sintesi: primo esito 6/10 PASS, secondo esito 10/10 PASS; esito della scheda uguale all'atteso del momento 8/10 (all'atteso corretto 9/10); schede finali con i validatori corretti 7/10 PASS; prime versioni ricostruite con i validatori corretti 4/4 PASS.

| Scenario | Primo esito | Secondo esito | Esito scheda | Esito atteso | Ri-validazione scheda finale | Prima versione ri-validata | Scostamento e decisione |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | PASS | – | PARZIALE | PARZIALE | PASS | – | no |
| 02 | FAIL | PASS | PARZIALE | PARZIALE | PASS | PASS | primo esito FAIL: domanda con `resolves` `partner` su un registro con la sola casella del coordinatore; ora ammessa (Tema 4). |
| 03 | PASS | – | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | PASS | – | no |
| 04 | FAIL | PASS | PARZIALE | PARZIALE | FAIL (Tema 9) | PASS | primo esito FAIL: `progetto` VERIFICATO dal frontespizio della bozza; scelta: il titolo nel frontespizio di una bozza datata identifica il progetto (VERIFICATO); la scheda finale, con DA_CONFERMARE, ora FAIL (Tema 9). |
| 05 | PASS | – | BLOCCATO_DA_DATI | PARZIALE | FAIL (Tema 2) | – | esito BLOCCATO_DA_DATI contro atteso PARZIALE: call citata con un requisito di consorzio riferito → `opportunita` DICHIARATO e tema «requisito di consorzio riferito da un terzo» (Tema 2); scheda finale FAIL. |
| 06 | PASS | – | PARZIALE | PARZIALE | PASS | – | no |
| 07 | FAIL | PASS | PARZIALE | PARZIALE | FAIL (Tema 9) | PASS | come 04 (Tema 9). |
| 08 | PASS | – | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | PASS | – | atteso con `organizzazione` DICHIARATO: «qualsiasi»/«tutti» riguarda call, programmi o progetti (Tema 1). |
| 09 | FAIL | PASS | PARZIALE | COMPLETO (condizionale, altrimenti PARZIALE) → PARZIALE | PASS | PASS | primo esito FAIL come 02 (Tema 4); atteso a esito unico PARZIALE: progetto non indicato, nessun partner letto (Tema 11). |
| 10 | PASS | – | COMPLETO | COMPLETO | PASS | – | no |

Temi corretti che riguardano questa skill: Tema 1, Tema 2, Tema 4, Tema 6, Tema 9, Tema 11. Elenco dei temi (le regole sono scritte nelle SKILL e nei modelli delle skill interessate e controllate dai validatori, con il modulo comune `scripts/validator_common.py`; restano valide le scelte della prova 1):

- Tema 1: «tutti»/«qualsiasi» rendono MANCANTE solo il dato a cui si riferiscono: `organizzazione` MANCANTE solo se la parola riguarda il soggetto («per qualsiasi organizzazione», «per tutti i nostri clienti»), DICHIARATO «organizzazione dell'utente» se riguarda call, programmi, proposte o progetti (controllo opt-in `subject_scope` del modulo comune per le 10 skill con `organizzazione`; nelle altre la regola è scritta).
- Tema 2: call citata senza codice né titolo ma con un contenuto (un tema, un requisito o un parametro riferito) → `opportunita` DICHIARATO con le parole dell'utente; MANCANTE solo senza alcun riferimento alla call; regole e requisiti riferiti da un terzo nella nota di `opportunita` e in `refused` con un tema proprio («requisito riferito da un terzo»).
- Tema 3: messaggi dei casi di prova con il contenuto che annunciano (nessun «…»), test che lo controlla.
- Tema 4: domande sulle caselle PROPOSTA: `resolves` con l'id della casella (chiedendone contenuto o testo) o con il nome del registro anche quando contiene solo caselle PROPOSTA.
- Tema 5: caselle PROPOSTA deterministiche: hierarchy, obbligatorie nella scheda operativa per i livelli della catena della modalità di gestione senza voci; institutional-framework, nessuna casella (un nesso che manca si chiede con una domanda); logical-framework e project-designer, una per livello o componente senza voci.
- Tema 6: formule e verbi del modulo comune: negazione ammessa («la skill non decide quale testo prevale»), «riferirsi» fra i verbi di perimetro delle domande, «contributo atteso dal topic» ammesso, effetti al presente («dimezza», «riduce») trattati come gli effetti futuri; test sulle domande e sulle formule d'esempio delle 14 SKILL.
- Tema 7: esempi allineati alla regola «come scritto»: `tipo` della Commissione qualificato solo dal testo o dall'utente (institutional-framework), `tipo_di_invito` solo se il testo o l'utente lo scrivono (call-finder).
- Tema 8: terzi e riscontri: in submission-checker un riscontro riferito da un terzo è `dichiarato`, aperto, con la provenienza; lo stato del controllo resta quello della lettura del requisito; in proposal-reviewer va in `refused` con il tema «riscontro riferito da un terzo».
- Tema 9: voci dal frontespizio e periodo: il titolo nel frontespizio di una bozza datata identifica `progetto` (VERIFICATO) in partnership-designer, come in logical-framework e project-designer; `periodo` solo dove il testo lo dichiara come periodo di applicazione, mai dalla data o dalla versione del documento.
- Tema 10: forma unica di CONFLITTO_FONTI nelle strutture: `fonti_ids`/`documenti_ids` con entrambi i testi, i valori che non divergono nei loro campi con i numeri in `fonti[].riportato`; nessun nesso quando la coppia cambia fra i due testi (la voce in CONFLITTO_FONTI, le controparti VERIFICATO ciascuna nel suo testo).
- Tema 11: NON_APPLICABILE e chiusura: attesi 09 con un esito unico per il messaggio dato; motivo del NON_APPLICABILE senza evento separato (tracker); riga NON_APPLICABILE con le parole dell'utente o il nome del livello (logical-framework); componente con sole voci NON_APPLICABILE presente (project-designer); categorie di fonte non pertinenti restano PROPOSTA salvo dichiarazione dell'utente (eligibility-checker, institutional-framework).
- Tema 12: altri punti dei rapporti decisi caso per caso (vedi sotto).

Altri punti segnalati dall'agente e decisione:

- Casella del coordinatore e registro vuoto (02, 09): Tema 4.
- `progetto` dal titolo della bozza (04, 07): Tema 9, VERIFICATO; scelta da confermare.
- Requisito riferito da un terzo (05): Tema 2, tema di rifiuto proprio.
- «Siamo il coordinatore» senza nome dell'ente (01): «organizzazione dell'utente» come partner coordinatore DICHIARATO; nessuna modifica.
- Partner letti nella sola bozza (04, 07): VERIFICATO sulla bozza incollata e datata; nessuna modifica.
