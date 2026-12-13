# Catene di metodo e relazioni

Struttura di metodo, **non** mappa dei fatti: le catene sotto dicono quali livelli cercare nei testi da incollare per una modalità di gestione, e sono le sole per cui la skill apre caselle PROPOSTA (`livelli`, campi di contenuto null). Nessuna riga dice come si chiama un livello, quale codice ha, quanto vale o quando scade: si legge nel testo incollato e datato, oppure resta DICHIARATO con le parole dell'utente.

## Modalità di gestione (fatto `modalita_gestione`)

| Valore | Dove si leggono di solito i testi | Catena di metodo (caselle PROPOSTA ammesse) |
| --- | --- | --- |
| `diretta` | pagine della call e del topic, work programme, regolamento del programma | `programma` → `work_programme` → `call` → `topic` |
| `concorrente` | programma nazionale o regionale adottato, avviso dell'autorità che lo gestisce | `programma` → `programma_nazionale_o_regionale` → `avviso` |
| `indiretta` | atto o pagina dell'organismo attuatore, suo avviso | `programma` → `avviso` |

La modalità si registra come detta dall'utente o letta nel testo; la skill non la deduce dal nome del programma. Lo stesso programma può avere linee con modalità diverse: in quel caso la modalità vale per la linea del punto di ingresso.

## Livelli facoltativi

`priorita_politica`, `qfp`, `piano_strategico`, `pilastro_o_cluster`, `destination`, `accordo_di_partenariato`, `priorita_o_obiettivo_specifico` si registrano solo se letti o detti: non sono livelli universali e la skill non apre caselle PROPOSTA per loro. Un livello non previsto per un programma non si crea per analogia con un altro programma.

## Relazioni (campo `relazione` dei nessi)

| Relazione | Quando si usa |
| --- | --- |
| `parte_di` | il testo dice che un livello è compreso in un altro (un topic nella call) |
| `attua` | il testo dice che un documento attua un programma o un obiettivo |
| `pubblicato_nell_ambito_di` | il testo dice che una call o un avviso è pubblicato nell'ambito di un work programme o di un programma |
| `indirizza` | il testo dice che un documento orienta un altro (un piano strategico e i work programme) |
| `finanziato_da` | il testo dice che un livello è finanziato da un fondo o da una linea di bilancio |
| `allineamento_dichiarato` | l'utente collega due livelli per interpretazione (DICHIARATO): non è un nesso letto |
| `altro` | relazione scritta che non rientra nelle precedenti, con le parole in `testo_letto` |

Ogni nesso letto porta il punto del testo (`riferimento_fonte`) e la data del documento; un nesso fra due livelli senza testo che lo dica non si scrive.
