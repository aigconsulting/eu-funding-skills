#!/usr/bin/env python3
"""Controllo di struttura locale della skill eu-funding-post-submission-tracker (solo libreria standard).

Verifica frontmatter, sezioni della SKILL, file del pacchetto, link interni, casi di prova (10 scenari con colonna
«Atteso» e riga «Stato»), copia del modulo comune e che l'esempio superi il validatore della skill. Non valida fonti né
comportamento dell'agente."""
from pathlib import Path
import importlib.util
import json
import re
import sys

skill = Path(__file__).resolve().parents[1]
expected = "eu-funding-post-submission-tracker"
validator = "validate_post_submission_tracker"
example = "references/example-post-submission-tracker.json"
required = ["SKILL.md", "references/post-submission-tracker-template.md", example, "references/test-cases.md",
            "scripts/check_skill.py", "references/evidence-protocol.md", "references/official-sources.md", f"scripts/{validator}.py", "scripts/validator_common.py", "scripts/test_post_submission_tracker.py"]
sections = ["## Obiettivo", "## Dati essenziali", "## Procedura", "## Rinvii", "## Rifiuti", "## Output",
            "## Stati ed esiti", "## Guardrail", "## Limiti"]
errors = [f"file mancante o vuoto: {p}" for p in required if not (skill / p).is_file() or (skill / p).stat().st_size == 0]
text = (skill / "SKILL.md").read_text(encoding="utf-8") if (skill / "SKILL.md").is_file() else ""
front = re.match(r"\A---\n(.*?)\n---\n", text, re.S)
if not front or not re.search(rf"(?m)^name:\s*{re.escape(expected)}\s*$", front.group(1)):
    errors.append(f"name/frontmatter non conforme per {expected}")
elif not re.search(r"(?m)^description:\s*\S+", front.group(1)) or not text[front.end():].strip().startswith("# "):
    errors.append(f"description/titolo mancante per {expected}")
if skill.name != expected:
    errors.append(f"cartella '{skill.name}' diversa dal nome della skill")
errors += [f"sezione mancante: {h}" for h in sections if not re.search(rf"(?m)^{re.escape(h)}\s*$", text)]
for ref in re.findall(r"\]\(((?:references|scripts)/[^)#]+)\)", text):
    if not (skill / ref).is_file():
        errors.append(f"link non trovato: {ref}")
for needle in ("skills-core 0.4.0", "BLOCCATO_DA_DATI", "BLOCCATO_DA_FONTI", "PARZIALE", "COMPLETO", "PROPOSTA",
               f"scripts/{validator}.py"):
    if needle not in text:
        errors.append(f"SKILL.md non cita: {needle}")
tc = (skill / "references/test-cases.md").read_text(encoding="utf-8") if (skill / "references/test-cases.md").is_file() else ""
rows = re.findall(r"(?m)^\| (\d+) \|", tc)
if rows != [str(i) for i in range(1, 11)]:
    errors.append(f"test-cases.md: attesi 10 scenari numerati 1-10 (trovati {rows})")
if "| Atteso |" not in tc or not re.search(r"(?m)^Stato: ", tc):
    errors.append("test-cases.md: colonna «Atteso» o riga «Stato» mancante")
if not errors:
    sys.path.insert(0, str(skill / "scripts"))
    spec = importlib.util.spec_from_file_location(validator, skill / "scripts" / f"{validator}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    errs = mod.validate(json.loads((skill / example).read_text(encoding="utf-8")))
    errors += [f"esempio non valido: {e}" for e in errs]
if errors:
    print("FAIL:\n- " + "\n- ".join(errors), file=sys.stderr)
    raise SystemExit(1)
print(f"PASS: struttura {expected}")
