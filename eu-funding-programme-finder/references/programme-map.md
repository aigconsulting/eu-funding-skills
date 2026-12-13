# Che cosa leggere in un testo di programma

Struttura di metodo, **non** mappa dei programmi: questo file non elenca programmi, non dice quale programma copre quale bisogno e non sostituisce la lettura dei testi. Un programma entra nel registro solo se l'utente lo nomina (DICHIARATO, aperto finché non si legge) o se si legge in un testo incollato e datato (VERIFICATO). La skill non apre voci per analogia con un programma noto.

## Campi del registro e dove si leggono di solito

| Campo | Che cosa cercare nel testo incollato | Se non si legge |
| --- | --- | --- |
| `nome` | denominazione del programma, fondo o strumento come scritta nell'atto o nella pagina | nome come detto dall'utente (DICHIARATO), mai completato o tradotto a memoria |
| `forma_sostegno` | la forma scritta del sostegno: sovvenzioni (`grant`), prestiti, garanzie, equity, premi, appalti (`appalto`), più forme (`misto`) | `null`: la forma non si deduce dal nome né dal tipo di programma |
| `modalita_gestione` | articolo o sezione che dice chi attua il programma: Commissione o agenzia (`diretta`), Stati membri e autorità di gestione (`concorrente`), organismi o intermediari incaricati (`indiretta`) | `null`; lo stesso programma può avere linee con modalità diverse: si registra la linea letta |
| `periodo` | periodo di programmazione o di applicazione come scritto | `null` |
| `budget` | dotazione o importo come scritto, con l'unità del testo | `null`: nessun importo a memoria |
| `descrizione` | una frase neutra su ciò che il testo dice che il programma sostiene, con «come scritto» | `null` |

## Domande di metodo prima di cercare le call

1. Il testo incollato è l'atto del programma, un work programme o una pagina ufficiale? Ciascuno è una categoria di `fonti_da_consultare`, con la sua data.
2. Il programma nominato dall'utente ha un testo incollato? Se no, la voce resta DICHIARATO e una domanda chiede il testo.
3. Due testi dicono cose diverse su forma, modalità, periodo o budget? La voce è in CONFLITTO_FONTI e una domanda chiede quale testo fa fede.
4. Il testo parla di un programma nazionale o regionale che attua un fondo? Si registra come letto; la collocazione nella catena è un rinvio a `eu-funding-hierarchy`.

## Cosa non entra nel registro

- Programmi non nominati né letti, anche se noti per esperienza.
- Ordinamenti, graduatorie, shortlist o «priorità di approfondimento».
- Giudizi di coerenza fra programma e obiettivo, di ammissibilità dell'organizzazione, di apertura di call.
- Importi, periodi o scadenze non scritti nel testo incollato né detti dall'utente.
