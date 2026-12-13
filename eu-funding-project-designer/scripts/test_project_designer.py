import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_project_designer as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-project-designer.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2027-03-10"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano voci da compilare o confermare"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def voce(s, iid):
    return next(x for x in s["voci"] if x["id"] == iid)


def missing():
    return {"value": None, "status": "MANCANTE", "note": None, "examined": False, "source_ref": None,
            "data_fonte": None, "fonti": []}


def slot(iid, comp):
    return {"id": iid, "componente": comp, "descrizione": None, "collegata_a": [], "unita": None, "baseline": None,
            "target": None, "periodo": None, "metodo_di_rilevazione": None, "testo_letto": None, "riferimento_fonte": None,
            "fonti_ids": [], "documenti_ids": [], "status": "PROPOSTA",
            "note": "casella proposta dalla skill: componente da compilare o confermare", "examined": False,
            "source_ref": None, "data_fonte": None, "fonti": []}


def unpasted(s):
    for f in s["fonti_da_consultare"]:
        f.update(status="PROPOSTA", examined=False, testo_incollato=False, source_ref=None, data_fonte=None,
                 riferimento_fonte=None, note="indicata dall'utente e non incollata")
    return s


class Base(unittest.TestCase):
    def assertRejected(self, s, fragment):
        e = vv.validate(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))

    def assertValid(self, s):
        self.assertEqual(vv.validate(s), [])


class ProjectDesigner(Base):
    def test_example_passes(self):
        self.assertValid(base())

    def test_numbers_only_as_said_or_read(self):
        s = base(); voce(s, "v5")["descrizione"] = "installazione di sensori di pressione su 60 km di rete"
        self.assertRejected(s, "non compaiono nella citazione")
        s = base(); voce(s, "v2")["descrizione"] = "perdite pari al 45% dell'acqua immessa"
        self.assertRejected(s, "non compaiono nel testo letto")
        s = base(); voce(s, "v9")["target"] = "800.000"
        self.assertRejected(s, "non compaiono nella citazione")

    def test_read_item_needs_pasted_text(self):
        s = base(); voce(s, "v3")["documenti_ids"] = []
        self.assertRejected(s, "voce esaminata")

    def test_proposta_slots_only_for_empty_structure_component(self):
        s = base(); s["voci"] = [v for v in s["voci"] if v["componente"] != "outcome"]
        for v in s["voci"]:
            v["collegata_a"] = [x for x in v["collegata_a"] if x != "v7"]
        self.assertRejected(s, "mancano: outcome")
        s["voci"].append(slot("v11", "outcome")); partial(s, "casella dell'outcome da compilare")
        self.assertValid(s)
        t = copy.deepcopy(s); t["voci"][-1]["descrizione"] = "outcome scritto dalla skill"
        self.assertRejected(t, "PROPOSTA è una casella vuota")
        t = copy.deepcopy(s); t["voci"].append(slot("v12", "contesto"))
        self.assertRejected(t, "casella PROPOSTA solo per un tipo obbligatorio")
        t = copy.deepcopy(s); t["voci"].append(slot("v12", "output"))
        self.assertRejected(t, "ha già una voce")

    def test_indicator_fields(self):
        s = base(); voce(s, "v6")["unita"] = "sensori"
        self.assertRejected(s, "solo per un indicatore")
        s = base(); voce(s, "v9")["baseline"] = None
        self.assertRejected(s, "COMPLETO incompatibile")
        partial(s, "baseline dell'indicatore non dichiarata")
        s["questions"] = [{"id": "q1", "text": "Qual è la baseline dell'indicatore sull'acqua immessa?", "resolves": "v9"}]
        self.assertValid(s)

    def test_no_quality_coherence_or_invented_values(self):
        for text in ("la logica d'intervento è solida", "progetto coerente con il topic", "target realistico",
                     "baseline stimata dalla skill", "la rete di sensori porterà a una riduzione delle perdite",
                     "obiettivo ambizioso", "la proposta sarà finanziata"):
            s = base(); voce(s, "v1")["note"] = text
            voce(s, "v1")["status"] = "DA_CONFERMARE"; voce(s, "v1")["descrizione"] = "contesto da confermare"
            partial(s)
            self.assertRejected(s, "formula di conclusione")
        s = base(); voce(s, "v9")["kpi"] = "x"
        self.assertRejected(s, "campo")

    def test_links(self):
        s = base(); voce(s, "v4")["collegata_a"] = ["v99"]
        self.assertRejected(s, "non è l'id")
        s = base(); voce(s, "v4")["collegata_a"] = ["v4"]
        self.assertRejected(s, "la voce stessa")

    def test_conflict_single_form(self):
        s = base(); v = voce(s, "v2")
        v.update(status="CONFLITTO_FONTI", note="lo studio e la bozza riportano valori diversi", examined=True,
                 descrizione=None, testo_letto=None, data_fonte=None, documenti_ids=["d1", "d2"],
                 source_ref="studio del 2026-10-15, sezione 2; bozza del 2027-03-01, sezione 1.2",
                 fonti=[{"source_ref": "studio del 2026-10-15, sezione 2", "examined": True, "data_fonte": "2026-10-15",
                         "riportato": "perdite pari al 30%"},
                        {"source_ref": "bozza del 2027-03-01, sezione 1.2", "examined": True, "data_fonte": "2027-03-01",
                         "riportato": "losses of about 25%"}])
        partial(s, "problema in conflitto fra studio e bozza")
        s["questions"] = [{"id": "q1", "text": "Quale testo fa fede per le perdite del distretto?", "resolves": "v2"}]
        self.assertValid(s)

    def test_not_applicable_read_item(self):
        s = base(); v = voce(s, "v9")
        v.update(status="NON_APPLICABILE", note="l'utente dichiara nel messaggio: «l'indicatore sull'acqua lo togliamo»",
                 examined=True, testo_letto="Indicator: water input to the network (example).",
                 riferimento_fonte="sezione 1.4 della bozza (esempio)", documenti_ids=["d1"],
                 source_ref="bozza della parte B, versione del 2027-03-01, sezione 1.4", data_fonte="2027-03-01",
                 unita=None, baseline=None, target=None, periodo=None, metodo_di_rilevazione=None)
        self.assertValid(s)

    def test_missing_project_blocks(self):
        s = unpasted(base()); s["voci"] = []; s["documenti"] = []
        s["progetto"] = missing()
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "progetto non indicato"
        s["questions"] = [{"id": "q1", "text": "Quale progetto deve descrivere la scheda?", "resolves": "progetto"}]
        self.assertValid(s)
        s["voci"] = [slot("v1", "obiettivo_generale")]
        self.assertRejected(s, "scheda bloccata")

    def test_content_opens_project(self):
        s = base(); s["progetto"] = missing(); partial(s)
        s["questions"] = [{"id": "q1", "text": "Quale progetto deve descrivere la scheda?", "resolves": "progetto"}]
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "progetto non indicato"
        self.assertRejected(s, "si apre con la voce minima")


if __name__ == "__main__":
    unittest.main()
