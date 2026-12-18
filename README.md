# EU Funding Skills

**Lingua / Language:** [Italiano](README.md) · [English](README.en.md)

Raccolta autonoma di skill per orientarsi nei finanziamenti dell'Unione europea, dalla struttura istituzionale alla ricerca dei finanziamenti, dalla progettazione e candidatura fino alla gestione documentale del Grant Agreement, dell'attuazione, della rendicontazione e della chiusura, nel rispetto della disciplina dello specifico avviso. Contenuti generali, senza riferimenti a specifici progetti aziendali.

<img width="1752" height="897" alt="image" src="https://github.com/user-attachments/assets/ffcb7967-5168-426f-8d97-2066b5f69a03" />

> **Nota lingua:** le skill sono scritte in italiano, ma la lingua di una `SKILL.md` **non vincola** quella della risposta per risultati affidabili l'agente deve rispettare la lingua richiesta dall'utente, mantenendo in forma originale citazioni, denominazioni ufficiali, identificativi e condizioni dei bandi. I modelli multilingue in genere comprendono istruzioni in italiano e in inglese, ma riconoscimento e interpretazione possono dipendere da modello, client, terminologia e richiesta: la traduzione integrale delle skill resta un'opzione valutata separatamente, non una funzione implementata.

## Skill disponibili

![Diagramma del ciclo EU Funding Skills: 18 skill distribuite in cinque macrofasi, dall'orientamento istituzionale alla chiusura del finanziamento](assets/eu-funding-lifecycle.svg)

[Apri il diagramma vettoriale SVG](assets/eu-funding-lifecycle.svg)

| Macrofase | Passaggi | Risultato documentale |
| --- | --- | --- |
| **1. Orientamento e opportunità** | Quadro UE → gerarchia fondi → programmi → call/topic | Individuazione della misura e delle fonti ufficiali |
| **2. Analisi e progettazione** | Ammissibilità → finanza → progetto → quadro logico → partenariato | Requisiti, budget e disegno progettuale motivati |
| **3. Candidatura** | Pianificazione → redazione → review → pre-check | Proposta e controlli documentali pre-invio |
| **4. Valutazione e accordo** | Tracciamento esiti → Grant Agreement | Esiti verificati e obblighi contrattuali documentati |
| **5. Esecuzione e chiusura** | Project management → reporting → closure | Evidenze di avanzamento, rendicontazione e obblighi residui |

Le fasi rappresentano un **percorso analitico e documentale**, non un flusso eseguito automaticamente. Il passaggio alla convenzione e alla gestione post-concessione presuppone gli atti effettivamente intervenuti; selezione, firma, erogazione e saldo sono eventi distinti. Ogni skill resta utilizzabile autonomamente quando dispone delle fonti e degli input necessari.

Il catalogo comprende **44 skill: 18 del ciclo principale e 26 specialistiche**, organizzate in sei aree. Le skill specialistiche non costituiscono passaggi obbligatori: si utilizzano secondo il progetto, la call e le evidenze disponibili.

### Ciclo principale (18)

1. [`eu-institutional-framework`](eu-institutional-framework/SKILL.md) — Scheda dei soggetti istituzionali UE (istituzioni, DG, agenzie, autorità) e dei nessi fra loro solo come letti negli atti e negli organigrammi incollati o nominati dall'utente, senza caselle PROPOSTA (un nesso che manca si chiede con una domanda); nessuna competenza, mandato, base giuridica o importo del QFP a memoria. Validatore formale della scheda.
2. [`eu-funding-hierarchy`](eu-funding-hierarchy/SKILL.md) — Scheda della catena dei finanziamenti (QFP, programma, work programme, call, topic; programma regionale e avviso nella gestione concorrente) con livelli e nessi solo come letti nei testi incollati o detti dall'utente e caselle PROPOSTA per la catena di metodo della modalità di gestione; nessun codice, importo, scadenza o collegamento a memoria. Validatore formale della scheda.
3. [`eu-funding-programme-finder`](eu-funding-programme-finder/SKILL.md) — Ricerca e registro dei programmi, fondi e strumenti UE per un obiettivo: con ricerca e lettura web cerca sulle fonti ufficiali e registra solo i programmi di cui ha letto il testo; senza strumenti, quelli nominati dall'utente o letti nei testi incollati (atto, work programme, pagina ufficiale), con forma del sostegno, modalità di gestione, periodo e budget come scritti; nessun programma proposto a memoria, nessuna graduatoria né scelta, nessuno stato di call. Validatore formale della scheda.
4. [`eu-funding-call-finder`](eu-funding-call-finder/SKILL.md) — Ricerca e registro delle call, dei topic e degli avvisi: con ricerca e lettura web cerca sulle fonti ufficiali e registra solo le call di cui ha letto la pagina; senza strumenti, quelle nominate dall'utente o lette nei testi incollati (pagina del topic o dell'avviso, call document, rettifiche), con stato, apertura, scadenza e budget solo come scritti; la rettifica che diverge è un conflitto fra fonti; nessuna call, scadenza o importo a memoria, nessuno stato dedotto dalla data di oggi, nessuna graduatoria. Validatore formale della scheda.
5. [`eu-funding-eligibility-checker`](eu-funding-eligibility-checker/SKILL.md) — Matrice requisito | prova | documento | stato: requisiti solo letti nei testi della call incollati (pagina del topic, call document, allegati generali, rettifiche) con la condizione come scritta, prove come dichiarate, lette nei documenti forniti o da fornire; nessuna conclusione di ammissibilità, nessun requisito dato per soddisfatto, nessuna soglia a memoria. Validatore formale della scheda.
6. [`eu-funding-financial-checker`](eu-funding-financial-checker/SKILL.md) — Registro dei parametri finanziari della call (tasso, costi indiretti, budget della call o del topic, contributo per progetto, massimale) solo come letti nei testi incollati o detti dall'utente e delle voci del budget come dichiarate o lette, con aritmetica sui soli valori indicati mostrata come tale (`scripts/show_arithmetic.py`); nessun contributo spettante, nessun tasso a memoria, nessun giudizio sulle spese. Validatore formale della scheda.
7. [`eu-funding-project-designer`](eu-funding-project-designer/SKILL.md) — Struttura del progetto per una call UE (contesto, problema, obiettivi, attività, output, outcome, impatto, indicatori, rischi e assunzioni) riempita solo con contenuti dichiarati o letti nei testi incollati, con caselle PROPOSTA vuote per i componenti della struttura senza voci; indicatori con unità, baseline, target, periodo e metodo solo come detti o scritti; nessun indicatore o target inventato, nessun giudizio di qualità o di coerenza. Validatore formale della scheda.
8. [`eu-funding-logical-framework`](eu-funding-logical-framework/SKILL.md) — Matrice del quadro logico per livelli (obiettivo generale, obiettivo specifico, output, attività) con logica d'intervento, indicatore, baseline, target, fonte di verifica e assunzioni solo come dichiarati o letti nei testi incollati, ogni riga collegata al livello superiore e caselle PROPOSTA vuote per i livelli senza righe; nessun indicatore, baseline o target inventato, nessun giudizio sulla logica verticale od orizzontale. Validatore formale della scheda.
9. [`eu-funding-partnership-designer`](eu-funding-partnership-designer/SKILL.md) — Requisiti di consorzio solo letti nei testi della call incollati, con la condizione come scritta, e registro dei partner (enti e ruoli, mai persone) come dichiarati o letti nella bozza della proposta e nelle lettere di impegno; casella PROPOSTA solo per il coordinatore da indicare; nessuna conclusione sul consorzio, nessuna soglia a memoria, nessun giudizio sui partner, nessun contatto. Validatore formale della scheda.
10. [`eu-funding-application-planner`](eu-funding-application-planner/SKILL.md) — Elementi da preparare per la domanda UE (sezioni della proposta, moduli, allegati, dichiarazioni, firme, registrazioni, budget) e termini, solo come letti nei testi incollati (call o avviso, modello della proposta, guida del portale) o dichiarati dall'utente, con la condizione come scritta; nessun calendario derivato né data ricavata dal termine, nessun requisito di formato a memoria, nessuna conclusione sulla prontezza della domanda. Validatore formale della scheda.
11. [`eu-funding-proposal-drafter`](eu-funding-proposal-drafter/SKILL.md) — Bozze di testo per le sezioni richieste della proposta UE, costruite solo su fatti dichiarati o letti nei testi incollati e sulla struttura del modello della proposta incollato, con ogni frase collegata ai fatti che la sostengono e la marcatura fissa di bozza da rivedere; nessun dato, cifra, partner, risultato o impegno inventato, nessuna promessa di esito, nessun invio. Validatore formale della scheda.
12. [`eu-funding-proposal-reviewer`](eu-funding-proposal-reviewer/SKILL.md) — Riscontro, sezione per sezione, di una versione identificata della proposta UE sui criteri e requisiti letti nei testi incollati (call o criteri, modello della proposta): presente con punto e citazione, assente nelle parti esaminate o da confermare; nessun punteggio, nessun giudizio di qualità, nessuna valutazione simulata né previsione di esito; suggerimenti solo come elenco degli elementi richiesti non trovati. Validatore formale della scheda.
13. [`eu-funding-submission-checker`](eu-funding-submission-checker/SKILL.md) — Lista dei controlli prima dell'invio: requisiti solo come letti nei testi incollati (call o avviso, guida del portale, modello della proposta) con la condizione come scritta e, sui file del pacchetto incollati, il riscontro (riscontrato con l'evidenza, non riscontrato, da confermare) o la dichiarazione dell'utente, che resta aperta; termini solo come scritti; nessuna conclusione «pronta per l'invio», nessun limite a memoria, nessun confronto di date, nessun invio. Validatore formale della scheda.
14. [`eu-funding-post-submission-tracker`](eu-funding-post-submission-tracker/SKILL.md) — Registro degli eventi dopo l'invio della proposta UE (ricevuta, comunicazioni dell'ente, richieste di chiarimenti o integrazioni, esito comunicato, invito alla preparazione dell'accordo) e dei termini, solo come letti nei testi incollati o dichiarati dall'utente, con date e termini come scritti; nessuna previsione di esito o di tempi, nessun termine calcolato, nessuna azione proposta o eseguita, nessun monitoraggio. Validatore formale della scheda.
15. [`eu-funding-grant-agreement-manager`](eu-funding-grant-agreement-manager/SKILL.md) — Registro delle clausole del Grant Agreement incollato (obblighi, scadenze, condizioni) con articolo e punto, valori come scritti; nessuna interpretazione né parere sulla firma. Validatore formale della scheda.
16. [`eu-funding-project-manager`](eu-funding-project-manager/SKILL.md) — Registro di work package, task, deliverable e milestone letti negli allegati del GA, con avanzamento solo da documenti forniti; nessun giudizio sui ritardi né date calcolate. Validatore formale della scheda.
17. [`eu-funding-reporting-manager`](eu-funding-reporting-manager/SKILL.md) — Registro di periodi, contenuti richiesti e costi per fase (letto, dichiarato, rendicontato, accettato) con aritmetica sui soli valori dichiarati; non decide l'ammissibilità né scrive il report. Validatore formale della scheda.
18. [`eu-funding-closure-manager`](eu-funding-closure-manager/SKILL.md) — Registro degli obblighi di chiusura e successivi letti nel GA, con periodi solo se scritti; non calcola saldo né date. Validatore formale della scheda.

### Skill specialistiche (26)

#### Intelligence e orientamento (3)

- [`eu-funding-project-intelligence`](eu-funding-project-intelligence/SKILL.md) — Registro dei progetti UE già finanziati come incollati dall'utente (schede CORDIS, KEEP, banche dati dei programmi) o dichiarati, con identificativo, programma, periodo, contributo e partecipanti come scritti, fonte e data; nessun progetto o importo a memoria, nessun benchmark, media o confronto di qualità. Validatore formale della scheda.
- [`eu-funding-similar-projects-finder`](eu-funding-similar-projects-finder/SKILL.md) — Ricerca dei progetti già finanziati vicini al progetto dell'utente nelle banche dati ufficiali (CORDIS, Kohesio, OpenCoesione, KEEP), registrati solo dopo averne letto la scheda, con fondo e campi come scritti e una vicinanza motivata (vicino, parziale, diverso) con lo spunto che offre; i progetti diversi restano come spunti per aggiornare l'idea o per un altro progetto. Nessun progetto o importo a memoria, nessuna previsione di finanziamento né graduatoria. Validatore formale della scheda.
- [`eu-funding-policy-alignment`](eu-funding-policy-alignment/SKILL.md) — Registro delle politiche e priorità UE citate nella call, nel work programme o nei documenti politici incollati, con il passaggio del progetto che l'utente o la proposta vi collegano; nessuna politica o target UE a memoria, nessun giudizio sul grado di allineamento. Validatore formale della scheda.
- [`eu-funding-synergy-designer`](eu-funding-synergy-designer/SKILL.md) — Registro degli altri finanziamenti e delle voci di costo con importi e periodi come dichiarati o letti, e regole su doppio finanziamento e cumulo lette nel GA e negli atti incollati; aritmetica solo su importi indicati, nessuna conclusione sul doppio finanziamento né combinazione raccomandata. Validatore formale della scheda.

#### Metodologie di progettazione (5)

- [`eu-funding-needs-assessment`](eu-funding-needs-assessment/SKILL.md) — Registro di problemi, cause, effetti e bisogni come dichiarati o letti nei testi incollati (call, proposta, studi e statistiche con data), con evidenza come scritta e priorità solo se dichiarata; nessun dato di contesto a memoria né gerarchia di priorità decisa dalla skill. Validatore formale della scheda.
- [`eu-funding-stakeholder-analysis`](eu-funding-stakeholder-analysis/SKILL.md) — Registro dei portatori di interesse come dichiarati o letti (verbali, lettere di sostegno, accordi), con ruolo, interesse, coinvolgimento previsto e influenza solo se dichiarata; nessuna matrice o punteggio deciso dalla skill e nessun dato personale. Validatore formale della scheda.
- [`eu-funding-theory-of-change`](eu-funding-theory-of-change/SKILL.md) — Catena di input, attività, output, outcome, impatti e assunzioni come dichiarati o letti, con collegamenti e meccanismi nelle parole della fonte; la skill propone solo caselle vuote e collegamenti, mai nessi causali o efficacia. Validatore formale della scheda.
- [`eu-funding-work-package-designer`](eu-funding-work-package-designer/SKILL.md) — Registro di work package, task, deliverable e milestone come dichiarati o letti (proposta, allegati, piano di lavoro), con periodi e mesi-persona come scritti; nessuna data calcolata, durata totale o cammino critico. Validatore formale della scheda.
- [`eu-funding-risk-manager`](eu-funding-risk-manager/SKILL.md) — Registro dei rischi letti nella proposta o negli allegati del GA (causa, evento, effetto, misure) con probabilità e impatto solo come dichiarati; nessun punteggio né livello. Validatore formale della scheda.

#### Valutazione economica e dell'impatto (5)

- [`eu-funding-impact-assessment`](eu-funding-impact-assessment/SKILL.md) — Attesi della call letti nel testo incollato e percorsi d'impatto per dimensione (scientifica, economico-tecnologica, sociale) come dichiarati o letti; nessuna stima quantitativa né giudizio d'impatto da parte della skill. Validatore formale della scheda.
- [`eu-funding-cost-benefit-analysis`](eu-funding-cost-benefit-analysis/SKILL.md) — Registro dell'analisi costi-benefici: orizzonte, tasso di sconto, metodo e prezzi ombra solo come dichiarati o letti nelle linee guida e nella call incollate, voci di costo e di beneficio con periodo e importo come scritti; aritmetica solo su valori indicati e mostrata come tale, nessun VAN, TIR o rapporto benefici/costi presentato come esito, nessuna sensitività inventata. Validatore formale della scheda.
- [`eu-funding-monitoring-evaluation`](eu-funding-monitoring-evaluation/SKILL.md) — Indicatori richiesti letti nella call o nel programma e indicatori del progetto con definizione, unità, baseline, target, fonte di verifica e frequenza come dichiarati o letti; nessun target o baseline proposto dalla skill. Validatore formale della scheda.
- [`eu-funding-innovation-assessment`](eu-funding-innovation-assessment/SKILL.md) — Stato dell'arte come registro di riferimenti (pubblicazioni, brevetti, progetti) dichiarati o letti, con la differenza solo come dichiarata o scritta; TRL di partenza e di arrivo solo come dichiarati o letti, collegati alla definizione del livello letta nel testo incollato; nessun giudizio di novità o di avanzamento, nessuna definizione di TRL a memoria. Validatore formale della scheda.
- [`eu-funding-sustainability-planner`](eu-funding-sustainability-planner/SKILL.md) — Misure di sostenibilità dopo il finanziamento per dimensione (finanziaria, istituzionale, tecnica) come dichiarate o lette (impegni, delibere, piani), con responsabile e fonte di finanziamento come scritti; nessuna stima di costi o entrate dopo il progetto né previsione di sostenibilità. Validatore formale della scheda.

#### Valorizzazione e diffusione (4)

- [`eu-funding-dissemination-planner`](eu-funding-dissemination-planner/SKILL.md) — Obblighi letti nel grant agreement o nella call (visibilità, open access, sfruttamento) e azioni di comunicazione, disseminazione e sfruttamento come dichiarate o lette, con pubblico, canale e indicatore solo se dichiarati; nessun indicatore inventato né conclusione sul rispetto degli obblighi. Validatore formale della scheda.
- [`eu-funding-ipr-manager`](eu-funding-ipr-manager/SKILL.md) — Registro di background e risultati con titolari e condizioni di accesso come dichiarati o letti, e regole lette nel GA e nel consortium agreement incollati; nessuna interpretazione giuridica, nessun giudizio di brevettabilità né ripartizione di titolarità. Validatore formale della scheda.
- [`eu-funding-business-model-designer`](eu-funding-business-model-designer/SKILL.md) — Elementi del modello di sfruttamento e di adozione (clienti o utenti, proposta di valore, canali, ricavi o coperture, costi, partner) come dichiarati o letti, con caselle vuote da compilare per gli elementi di base; nessuna stima di mercato, prezzo, ricavo o quota, nessun punto di pareggio né giudizio di sostenibilità economica. Validatore formale della scheda.
- [`eu-funding-replication-scaling`](eu-funding-replication-scaling/SKILL.md) — Condizioni di replicabilità e trasferibilità (requisiti, capacità, risorse, adattamenti) come dichiarate o lette, con caselle vuote da compilare, e contesti target solo come dichiarati o letti; nessuna previsione di diffusione né potenziale di scala stimato. Validatore formale della scheda.

#### Compliance e controlli (7)

- [`eu-funding-ethics-assessment`](eu-funding-ethics-assessment/SKILL.md) — Domande della self-assessment etica come lette nel modulo incollato, con le risposte dichiarate dall'utente e le evidenze richieste; nessun giudizio etico, nessuna conclusione di assenza di questioni etiche, nessun parere dato per ottenuto senza documento. Validatore formale della scheda.
- [`eu-funding-dnsh-checker`](eu-funding-dnsh-checker/SKILL.md) — Registro DNSH dei sei obiettivi ambientali con quanto dichiarato dall'utente e le regole lette nella call, nella guida e nell'autovalutazione incollate; nessuna conclusione sul rispetto del principio, nessun criterio tecnico a memoria né classificazione di tassonomia. Validatore formale della scheda.
- [`eu-funding-gender-equality`](eu-funding-gender-equality/SKILL.md) — Requisiti del piano per la parità di genere (GEP) letti nella call o nelle linee guida incollate, evidenze dichiarate o documentate e dimensione di genere solo come dichiarata; nessuna conclusione sull'idoneità del GEP, nessuna statistica su persone. Validatore formale della scheda.
- [`eu-funding-data-management`](eu-funding-data-management/SKILL.md) — Registro dei dataset (tipo, formato, volume, accesso, licenza, conservazione) come dichiarati o letti nel DMP, con le regole su gestione dei dati e accesso aperto lette nel GA o nel programma incollati; nessun giudizio FAIR, nessun obbligo di open access a memoria. Validatore formale della scheda.
- [`eu-funding-state-aid-checker`](eu-funding-state-aid-checker/SKILL.md) — Scheda per lo screening di aiuti di Stato, de minimis, GBER e cumulo: registro degli aiuti ricevuti come dichiarati o letti e regole del regime lette nei testi incollati; nessuna qualificazione dell'aiuto, nessun massimale o intensità a memoria, nessun calcolo del residuo. Validatore formale della scheda.
- [`eu-funding-procurement-checker`](eu-funding-procurement-checker/SKILL.md) — Registro delle regole su acquisti e subappalti lette nel testo incollato e degli acquisti dichiarati o documentati; nessuna soglia a memoria né conclusione di conformità. Validatore formale della scheda.
- [`eu-funding-audit-readiness`](eu-funding-audit-readiness/SKILL.md) — Registro delle evidenze richieste dal testo incollato e della loro disponibilità dichiarata o documentata; nessun giudizio di prontezza né stima di rettifiche. Validatore formale della scheda.

#### Qualità della candidatura (1)

- [`eu-funding-evaluator-simulator`](eu-funding-evaluator-simulator/SKILL.md) — Griglia dei criteri di valutazione: criteri, sottocriteri, pesi, soglie e scala letti nella call, nel work programme o nel modello incollati, con i passaggi della proposta collegati a ciascun criterio; punteggi solo come autovalutazione dichiarata dall'utente o letti in un Evaluation Summary Report incollato; nessun punteggio, punto forte o debole, soglia o graduatoria decisi dalla skill (il nome della skill resta per compatibilità). Validatore formale della scheda.

## Ordine operativo

**Quadro istituzionale → Gerarchia → Programma → Call/topic → Ammissibilità → Analisi finanziaria → Progettazione → Quadro logico → Partenariato → Piano di candidatura → Redazione → Revisione → Pre-check → Esiti → Grant Agreement → Gestione progetto → Reporting → Chiusura.** È possibile eseguire le singole skill autonomamente quando si conoscono già programma e topic.

## Installazione

Le skill seguono lo standard **Agent Skills**: ogni cartella contiene `SKILL.md` e, dove previsti, `references/` e `scripts/`, quindi lo stesso pacchetto funziona con Claude Code, OpenCode e gli altri client compatibili. Installare significa rendere disponibili le cartelle `eu-funding-*` nella directory di skill del client.

### Installazione da GitHub, senza clonare

Claude Code e OpenCode non installano una skill da un link: si scarica il pacchetto e lo si copia nella directory di skill. Un solo comando, da qualsiasi terminale:

```bash
TMP="$(mktemp -d)" && curl -fsSL https://github.com/aigconsulting/eu-funding-skills/archive/refs/heads/main.tar.gz | tar -xz -C "$TMP" --strip-components=1 && mkdir -p ~/.claude/skills && cp -R "$TMP"/eu-* ~/.claude/skills/ && rm -rf "$TMP"
```

Sostituisci `~/.claude/skills` con `.claude/skills` (progetto), `~/.config/opencode/skills` o `.opencode/skills`. In alternativa incolla il link all'agente e chiedi di installare le skill da `https://github.com/aigconsulting/eu-funding-skills`: scarica l'archivio e copia le cartelle.

### OpenCode: skill direttamente da URL

OpenCode legge un catalogo HTTP, quindi non serve copiare nulla. Aggiungi in `opencode.json` (globale o di progetto):

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "skills": ["https://raw.githubusercontent.com/aigconsulting/eu-funding-skills/main"]
}
```

`index.json` elenca file e versione di ogni skill; OpenCode scarica il contenuto in cache e lo rinnova quando la versione cambia (`/reload` per applicare).

### Nel repository: `/install`

Apri questa cartella in Claude Code o OpenCode e invoca `/install` (`@install` in OpenCode): la skill `.claude/skills/install/SKILL.md` chiede la destinazione, copia o collega le cartelle, esegue i controlli statici e riporta come invocare le skill. Per rimuoverle basta chiederlo alla stessa skill: elimina solo le cartelle `eu-funding-*`.

### Installazione manuale da una copia locale

```bash
DEST="$HOME/.claude/skills"     # oppure .claude/skills, ~/.config/opencode/skills, .opencode/skills, ~/.agents/skills
mkdir -p "$DEST"
for d in eu-*/; do cp -R "$d" "$DEST/${d%/}"; done
```

Sostituendo `cp -R` con `ln -sfn "$PWD/${d%/}" "$DEST/${d%/}"` le skill restano collegate al repository e ne seguono gli aggiornamenti.

### Dove metterle

| Client | Ambito | Destinazione |
| --- | --- | --- |
| Claude Code | personale (tutti i progetti) | `~/.claude/skills/<skill>/SKILL.md` |
| Claude Code | progetto (da committare per condividerlo) | `.claude/skills/<skill>/SKILL.md` |
| Claude Code | plugin | `<plugin>/skills/<skill>/SKILL.md` |
| OpenCode | globale | `~/.config/opencode/skills/<skill>/SKILL.md` (o `$XDG_CONFIG_HOME/opencode/skills`) |
| OpenCode | progetto | `.opencode/skills/<skill>/SKILL.md` |
| Altri client Agent Skills | globale | `~/.agents/skills/<skill>/SKILL.md` |

### Uso

- **Claude Code:** `/skills` elenca le skill, `/eu-funding-hierarchy` la invoca. Se la directory di skill non esisteva all'avvio della sessione, eseguire `/reload-skills`.
- **OpenCode:** `@eu-funding-hierarchy` la carica, oppure si attiva da sola quando pertinente; `/reload` ricarica la configurazione. OpenCode cerca le skill anche in `~/.claude/skills` e `~/.agents/skills` (e nelle rispettive directory di progetto), quindi l'installazione per Claude Code è già sufficiente. Directory aggiuntive si possono elencare nella chiave `skills` di `opencode.json(c)`.
- **Altri client:** caricano le cartelle `eu-funding-*` dalla propria directory di skill; `~/.agents/skills` è la convenzione condivisa. Per i client che leggono soltanto un file di istruzioni di progetto (`AGENTS.md`, `CLAUDE.md`, regole dell'editor) conviene rimandare al `SKILL.md` della skill pertinente, che resta la fonte unica.

## Controlli statici

Dalla radice del pacchetto:

```bash
set -e
for script in eu-*/scripts/check_skill.py; do python3 "$script"; done
for script in eu-*/scripts/test_*.py; do [ ! -f "$script" ] || python3 "$script"; done
python3 dossier/test_dossier.py
python3 scripts/check_index.py
```

I controlli `check_skill.py` attestano **solo struttura, metadati e coerenza locale**, non capacità agentiche o conformità giuridica. Le skill al modello pilota aggiungono i test unitari del proprio validatore formale (`scripts/test_<nome>.py`). Nessuno è una verifica di conformità normativa. Le fonti devono essere verificate all'atto dell'uso; i casi nei file `references/test-cases.md` non sono test agentici eseguiti. Nessuna skill presenta domande di finanziamento, risponde a richieste delle autorità, effettua registrazioni o controlli ricorrenti autonomi. La lista dei controlli di `eu-funding-submission-checker` non dice che la domanda è pronta per l'invio, non certifica ammissibilità e non è una ricevuta di invio.

**Validatori dei lotti pilota (primo lotto: skill 15-18, risk-manager, procurement-checker, audit-readiness; secondo lotto: dnsh-checker, ethics-assessment, gender-equality, state-aid-checker, data-management, ipr-manager, synergy-designer; terzo lotto: needs-assessment, stakeholder-analysis, theory-of-change, work-package-designer, monitoring-evaluation, impact-assessment, dissemination-planner, sustainability-planner; quarto lotto: evaluator-simulator, cost-benefit-analysis, innovation-assessment, policy-alignment, project-intelligence, replication-scaling, business-model-designer; lotto S1 delle skill strutturate: institutional-framework, hierarchy, programme-finder, call-finder, eligibility-checker, financial-checker, partnership-designer; lotto S2: project-designer, logical-framework, application-planner, proposal-drafter, proposal-reviewer, submission-checker, post-submission-tracker).** Con il quarto lotto tutte le 29 skill sintetiche sono al modello pilota; il lotto S1 porta al modello pilota le prime sette skill del ciclo principale (registri solo come dichiarati o letti nei testi incollati, aritmetica mostrata come tale, nessuna conclusione di merito); il lotto S2 le sette skill di progettazione, redazione, revisione, invio e post-invio (strutture riempite solo con contenuti dichiarati o letti, bozze con ogni frase collegata a un fatto, riscontri e controlli con citazione, nessun punteggio, nessuna conclusione «pronta per l'invio», nessuna previsione di esito né data calcolata). Ogni skill ha il proprio validatore formale della scheda JSON in `scripts/validate_<nome>.py`, con esempio in `references/example-<nome>.json` (dati inventati) e test unitari in `scripts/test_<nome>.py`. Il validatore funziona dalla sola cartella della skill (`python3 scripts/validate_<nome>.py references/example-<nome>.json`): il modulo comune `scripts/validator_common.py` della radice è copiato in ogni skill pilotata e la copia è tenuta identica da `python3 scripts/sync_common.py` (la CI esegue `--check`, i test comuni `scripts/test_validator_common.py` e ogni validatore sul proprio esempio, anche da copia isolata). Il validatore controlla forma, stati e frasi vietate; non attesta la correttezza del contenuto.

## CI

Il workflow `.github/workflows/ci.yml` esegue, a ogni pull request e push su `main`, gli stessi comandi documentati sopra: controlli statici `check_skill.py`, test unitari `test_*.py` e congruenza del catalogo `index.json` tramite `scripts/check_index.py` (esistenza dei file elencati, assenza di file non catalogati, formato della versione; vedi l'intestazione dello script per la ricetta delle versioni). Nessuna credenziale, nessun accesso a portali di finanziamento, nessuna chiamata a modelli: meno di due minuti su un runner `ubuntu-latest` a esecuzione (~5–10 minuti/mese su docina di PR), senza schedulazioni ricorrenti.

### Cosa NON prova la CI

La CI attesta **solo struttura, metadati, coerenza locale e validità aritmetica dei validatori deterministici**. **Non** prova: l'esattezza delle regole dei bandi, l'accessibilità delle fonti al momento dell'uso, la correttezza sostanziale delle proposte, la conformità giuridica delle uscite o il comportamento reale degli agenti. Le prove end-to-end con agente sono tracciate in issue specifiche (vedi la issue di validazione end-to-end del repository).

## Dossier progettuale condiviso

La cartella [`dossier/`](dossier/) contiene una proposta di **formato di scambio** fra le skill: schema minimo versionato ( [`dossier.schema.json`](dossier/dossier.schema.json) ), esempio [sintetico](dossier/example-dossier.json), validatore deterministico ( `python3 dossier/check_dossier.py <file.json>` ) e [test unitari](dossier/test_dossier.py). Il dossier è **opzionale**, funziona su file locali senza persistenza remota e consegna l'evidenza dei passaggi fra le skill (`opportunita`, `evidenze`, `requisiti`, `progetto`, `finanza`, `revisioni`) con gli stati `VERIFICATO`, `DA_CONFERMARE`, `IPOTESI`, `PROPOSTA`, `DECISIONE_APPROVATA`, `MANCANTE`, `NON_APPLICABILE`; una rettifica del bando **non conferma** automaticamente osservazioni precedenti (sistema del `ultima_verifica` — [README dossier](dossier/README.md)). Non è un servizio né un archivio di dati personali.

## Stati ed esiti (vocabolario comune)
Le sigle di stato seguono progressivamente il [vocabolario comune](https://github.com/aigconsulting/skills-core/blob/main/status-vocabulary.md) di skills-core (bozza 0.2.0). Migrazione in corso, per fasi. Fase 1: `BLOCCATA_DA_FONTI` è ora `BLOCCATO_DA_FONTI` (anche nello stato di review di `validate_review.py`). Fase 2: `NON_VERIFICATO` nei testi è ora `NON_VERIFICABILE` (fonte o evidenza non reperibile) e `DATI_INSUFFICIENTI` è ora `BLOCCATO_DA_DATI`. Fase 3: i valori imposti da codice e dati sono migrati (`REQUIREMENT_KINDS` di `validate_draft.py` e tipi di requisito di application-planner → `NON_VERIFICABILE`; `modalita_gestione` del dossier → `NON_VERIFICABILE`; `DA_VERIFICARE` nei validatori di tracker, pre-check e review → `DA_CONFERMARE`). **Cambio non retrocompatibile**: i file JSON già prodotti con le vecchie sigle non superano più i validatori e vanno aggiornati. Con il lotto S2 i validatori `validate_draft.py`, `validate_review.py`, `validate_precheck.py` e `validate_tracker.py` sono stati sostituiti da `validate_<nome>.py` sul modulo comune, con il vocabolario skills-core 0.4.0. La CI esegue ora il controllo del vocabolario in modalità `--strict`. Controllo: `python3 <skills-core>/scripts/check_status_vocabulary.py .`

## Versioni

- Catalogo: 44 skill; le 26 aggiunte sono bozze operative, non validazioni agentiche.
- Ultima versione storica documentata del pacchetto: **v0.11**, 10 novembre 2026. Il catalogo corrente usa versioni per skill in `index.json`.
- v0.11 aggiunge la skill `.claude/skills/install` (`/install`, `@install`), il catalogo HTTP `index.json` per installare le skill in OpenCode da URL e le istruzioni di installazione per Claude Code, OpenCode e gli altri client Agent Skills. Se modifichi i file di una skill, rigenera `index.json` con la nuova versione.

## Ciclo post-concessione

Le fasi 15–18 dell'elenco principale si applicano dopo gli eventi documentati di selezione, sottoscrizione ed efficacia della convenzione. Le skill relative a Grant Agreement, gestione del progetto, reporting e chiusura sono guide documentali e non sostituiscono i controlli dell'autorità finanziatrice. Non presumono che la selezione equivalga a una convenzione firmata o a un pagamento ricevuto.

### Interoperabilità con Business Funding Skills

Il dossier canonico per questo repository resta `eu-funding-skills/dossier@v1`. Il repository [Business Funding Skills](https://github.com/aigconsulting/business-funding-skills) mette a disposizione un formato distinto e un convertitore **unidirezionale, limitato ai GRANT UE**. La conversione non eleva stati e trasferisce dati di progetto o finanza **solo quando esplicitamente mappabili**; campi non supportati bloccano l'export. Il risultato va controllato tramite `dossier/check_dossier.py`. Non è presente una sincronizzazione automatica tra repository né un meccanismo di aggiornamento del dossier.
