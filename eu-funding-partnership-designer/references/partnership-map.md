# Temi dei requisiti di consorzio e campi del registro dei partner

Struttura di metodo, **non** elenco di regole: questo file dice dove cercare nei testi della call e come registrare ciò che si legge. Nessuna riga dice quanti partner o paesi servono: si legge nel testo incollato e si riporta in `condizione_come_scritta`.

## Temi (`requisiti_consorzio[].tema`)

| Tema | Che cosa cercare nel testo incollato | Dove si legge di solito |
| --- | --- | --- |
| `numero_e_composizione` | numero di partecipanti, indipendenza, composizione richiesta, come scritti | call document, regole di partecipazione |
| `paesi` | paesi o regioni in cui i partecipanti sono stabiliti, come scritti | call document, allegati generali, avviso |
| `ruoli` | coordinatore, beneficiari, entità affiliate, partner associati, come definiti nel testo | call document, regole di partecipazione |
| `tipo_di_ente` | tipi di ente ammessi o richiesti, come scritti | pagina del topic, avviso |
| `candidatura_individuale` | se il testo ammette o esclude la candidatura di un solo soggetto | call document, pagina del topic |
| `partner_associati_e_terzi` | partner associati, terzi, subappalti, come scritti | call document, regole di partecipazione |
| `altro` | altre condizioni sul consorzio, con le parole in `testo_letto` | — |

Le regole di un programma non valgono per un altro programma né per un'altra azione dello stesso programma: ogni requisito porta il punto del testo che lo dice.

## Registro dei partner (`partner[]`)

| Campo | Contenuto | Da dove viene |
| --- | --- | --- |
| `denominazione` | nome dell'ente come detto o scritto | messaggio dell'utente, bozza della proposta, lettera di impegno |
| `ruolo` | etichetta della lista chiusa come detta o scritta | idem |
| `paese` | paese come detto o scritto | idem |
| `tipo_ente` | etichetta della lista chiusa | idem |
| `apporto` | che cosa l'ente porta, come detto o scritto | idem |

- Un ente nominato dall'utente è DICHIARATO e resta aperto; si chiude (VERIFICATO) solo con la bozza della proposta o la lettera di impegno incollate.
- Un record pubblico di progetti passati (scheda di progetto, profilo di partner search) dice che un ente ha partecipato a qualcosa, non che aderisce: la voce resta al massimo DA_CONFERMARE.
- Nessun nome di persona, titolo, recapito: il registro è di enti.

## Cosa la scheda non fa

- Non confronta i partner con i requisiti (nessuna colonna «coperto»).
- Non assegna ruoli, quote di lavoro o budget: restano decisioni dell'utente.
- Non cerca né propone enti; la sola casella PROPOSTA è il coordinatore da indicare, senza nome.
