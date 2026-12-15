import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_logical_framework as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-logical-framework.json").read_text(encoding="utf-8"))


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano celle da compilare o confermare"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def riga(s, iid):
    return next(x for x in s["righe"] if x["id"] == iid)


def missing():
    return {"value": None, "status": "MANCANTE", "note": None, "examined": False, "source_ref": None,
            "data_fonte": None, "fonti": []}


def slot(iid, lv, sup=None):
    return {"id": iid, "livello": lv, "superiore_id": sup, "descrizione": None, "indicatore": None, "baseline": None,
            "target": None, "fonte_di_verifica": None, "assunzioni": None, "testo_letto": None, "riferimento_fonte": None,
            "fonti_ids": [], "documenti_ids": [], "status": "PROPOSTA",
            "note": "casella proposta dalla skill: riga da compilare o confermare", "examined": False,
            "source_ref": None, "data_fonte": None, "fonti": []}


class Base(unittest.TestCase):
    def assertRejected(self, s, fragment):
        e = vv.validate(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(vv.validate(s), [])


class LogicalFramework(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_cells_only_as_said_or_read(self):
        s = base(); riga(s, "r2")["target"] = "800.000 metri cubi all'anno"
        self.assertRejected(s, "non compaiono nella citazione")
        s = base(); riga(s, "r3")["baseline"] = "5 km"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); riga(s, "r4")["baseline"] = "0"
        self.assertRejected(s, "non compaiono nella citazione")  # nessuno zero al posto di una baseline ignota

    def test_missing_cell_keeps_sheet_open(self):
        s = base(); riga(s, "r2")["fonte_di_verifica"] = None
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "fonte di verifica dell'obiettivo specifico non dichiarata")
        s["questions"] = [{"id": "q1", "text": "Con quale fonte si verifica l'acqua immessa in rete?", "resolves": "r2"}]
        self.assertValid(s)

    def test_vertical_links(self):
        s = base(); riga(s, "r3")["superiore_id"] = "r1"
        self.assertRejected(s, "livello immediatamente superiore")
        s = base(); riga(s, "r1")["superiore_id"] = "r2"
        self.assertRejected(s, "livello più alto")
        s = base(); riga(s, "r4")["superiore_id"] = "r9"
        self.assertRejected(s, "non è l'id di una riga")
        s = base(); riga(s, "r4")["superiore_id"] = None
        self.assertRejected(s, "senza collegamento")

    def test_proposta_slots(self):
        s = base(); s["righe"] = [r for r in s["righe"] if r["id"] != "r4"]
        self.assertRejected(s, "mancano: attivita")
        s["righe"].append(slot("r9", "attivita", "r3")); partial(s, "riga delle attività da compilare")
        self.assertValid(s)
        t = copy.deepcopy(s); t["righe"][-1]["indicatore"] = "numero di sensori"
        self.assertRejected(t, "PROPOSTA è una casella vuota")
        t = copy.deepcopy(s); t["righe"].append(slot("r10", "output", "r2"))
        self.assertRejected(t, "ha già una voce")

    def test_no_judgement_on_logic_or_proposed_values(self):
        for text in ("la logica verticale è solida", "matrice coerente con la call", "target realistico",
                     "indicatore SMART proposto", "baseline stimata", "i sensori porteranno a minori perdite",
                     "la proposta passerà la valutazione"):
            s = base(); r = riga(s, "r4")
            r.update(status="DA_CONFERMARE", note=text); partial(s)
            self.assertRejected(s, "formula di conclusione")
        s = base(); riga(s, "r1")["logica_verticale"] = "ok"
        self.assertRejected(s, "campo")

    def test_conflict_single_form(self):
        s = base(); s["documenti"].append({"id": "d2", "categoria": "studio_o_dati", "descrizione": "studio sulle perdite",
                                           "fornito": True, "status": "VERIFICATO", "note": "documento incollato ed esaminato",
                                           "examined": True, "source_ref": "studio datato 2026-10-15, sezione 2",
                                           "data_fonte": "2026-10-15", "fonti": []})
        r = riga(s, "r1")
        r.update(status="CONFLITTO_FONTI", note="la bozza e lo studio riportano baseline diverse", baseline=None,
                 testo_letto=None, data_fonte=None, documenti_ids=["d1", "d2"],
                 source_ref="bozza del 2027-03-01, tabella 1.4; studio del 2026-10-15, sezione 2",
                 fonti=[{"source_ref": "bozza del 2027-03-01, tabella 1.4", "examined": True, "data_fonte": "2027-03-01",
                         "riportato": "Baseline: 4,1 million m3 (2026) | Target: 3,6 million m3 (2031)"},
                        {"source_ref": "studio del 2026-10-15, sezione 2", "examined": True, "data_fonte": "2026-10-15",
                         "riportato": "prelievo di 4,4 milioni di metri cubi"}])
        partial(s, "baseline in conflitto fra bozza e studio")
        s["questions"] = [{"id": "q1", "text": "Quale testo fa fede per la baseline del prelievo?", "resolves": "r1"}]
        self.assertValid(s)
        # Seconda prova cieca UE, Tema 10: le celle che non divergono restano, con i numeri in ciò che i testi riportano.
        r["fonti"][0]["riportato"] = "Baseline: 4,1 million m3 (2026)"
        self.assertRejected(s, "devono comparire in ciò che i testi riportano")

    def test_not_applicable_level(self):
        s = base(); r = riga(s, "r4")
        r.update(status="NON_APPLICABILE", note="l'utente dichiara nel messaggio: «il modello non chiede le attività nella matrice»",
                 descrizione="attività")
        self.assertValid(s)
        # Seconda prova cieca UE, Tema 11: descrizione = parole dell'utente o nome del livello, mai una descrizione aggiunta.
        r["descrizione"] = "le attività"
        self.assertValid(s)
        r["descrizione"] = "attività del progetto"
        self.assertRejected(s, "mai una descrizione aggiunta")

    def test_missing_project_blocks(self):
        s = base(); s["righe"] = []; s["documenti"] = []
        for f in s["fonti_da_consultare"]:
            f.update(status="PROPOSTA", examined=False, testo_incollato=False, source_ref=None, data_fonte=None,
                     riferimento_fonte=None, note="indicata dall'utente e non incollata")
        s["progetto"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "progetto non indicato"
        s["questions"] = [{"id": "q1", "text": "Quale progetto deve descrivere la matrice?", "resolves": "progetto"}]
        self.assertValid(s)
        s["righe"] = [slot("r1", "obiettivo_generale")]
        self.assertRejected(s, "scheda bloccata")


if __name__ == "__main__":
    unittest.main()
