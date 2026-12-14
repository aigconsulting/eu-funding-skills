# Protocollo del riscontro

Questo protocollo dice **come** si registra un riscontro; non contiene criteri, pesi o soglie di alcuna call. Ogni criterio o requisito si legge solo nei testi che l'utente incolla (categorie `call_o_criteri`, `modello_della_proposta`); ogni riscontro si legge solo nella proposta incollata (documento `proposta` o `allegato_della_proposta`).

## Baseline

- Identità dell'opportunità (`opportunita`) e della versione della proposta (`proposta`), come dette o lette; due versioni della proposta senza dire quale esaminare: `proposta` DA_CONFERMARE e una domanda.
- Testi dei criteri e del modello incollati, ciascuno con la sua data o versione; senza data al massimo DA_CONFERMARE.
- Il riscontro vale per le **parti esaminate** della proposta: se è incollata solo una sezione, «assente» vale solo per quella sezione e la nota lo dice.

## Riscontro per elemento

| Campo | Contenuto |
| --- | --- |
| `tipo_elemento` | etichetta di lavoro: `criterio_di_valutazione`, `sottocriterio`, `requisito_di_contenuto`, `requisito_formale`, `altro` |
| `descrizione` e `testo_letto` | il nome dell'elemento e le parole del testo dei criteri o del modello, con `riferimento_fonte` |
| `riscontro` | `presente` (con `punto_proposta` e `citazione_proposta`), `assente` (nelle parti esaminate), `da_confermare` (con una nota che dice che cosa manca), `null` (proposta non incollata, voce in conflitto o non applicabile) |
| `punto_proposta`, `citazione_proposta` | dove si trova nella proposta e con quali parole |

«Presente» dice che nella proposta c'è un passaggio che risponde all'elemento, non che risponde bene. «Assente» non dice che la proposta sarà esclusa. Il riscontro è una constatazione testuale, mai un giudizio.

## Che cosa non si fa

- Nessun punteggio, voto, gravità, priorità, soglia, probabilità o classifica; nessuna valutazione simulata di un valutatore o della commissione.
- Nessun giudizio di qualità sul testo («debole», «generico», «eccellente», «convincente»).
- Nessuna riscrittura e nessun consiglio di stile: i suggerimenti sono solo l'elenco degli elementi richiesti che non si trovano nella proposta (riscontri `assente`).
- Nessun criterio di un altro programma, di un'altra call o di un'edizione precedente; nessun criterio a memoria.
- Se due testi incollati formulano diversamente lo stesso criterio (call document e rettifica), la voce è in CONFLITTO_FONTI e una domanda chiede quale testo fa fede.
