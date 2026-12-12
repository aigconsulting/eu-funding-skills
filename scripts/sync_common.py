#!/usr/bin/env python3
"""Copia il modulo comune dei validatori nelle skill che hanno un validatore pilotato (solo libreria standard).

Sorgente unico: scripts/validator_common.py. Destinazioni: ogni cartella eu-*/scripts/ che contiene un
validate_*.py che importa `validator_common` (le skill installate una per una devono funzionare senza il resto del
repo, quindi portano una copia identica del modulo).

Uso:
  python3 scripts/sync_common.py          copia la sorgente nelle skill (crea o sovrascrive la copia)
  python3 scripts/sync_common.py --check  non scrive nulla; esce con 1 se una copia manca o differisce
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "scripts" / "validator_common.py"


def targets() -> list[Path]:
    out = []
    for skill in sorted(p for p in ROOT.iterdir() if p.is_dir() and p.name.startswith("eu-")):
        validators = sorted((skill / "scripts").glob("validate_*.py"))
        if any("import validator_common" in v.read_text(encoding="utf-8") for v in validators):
            out.append(skill / "scripts" / "validator_common.py")
    return out


def main(argv: list[str]) -> int:
    check = argv[1:] == ["--check"]
    if argv[1:] and not check:
        print(__doc__)
        return 2
    source = SOURCE.read_bytes()
    bad = []
    for dest in targets():
        rel = dest.relative_to(ROOT).as_posix()
        if dest.is_file() and dest.read_bytes() == source:
            print(f"OK   {rel}")
            continue
        if check:
            bad.append(rel)
            print(f"DIFF {rel}" if dest.is_file() else f"MANCA {rel}")
        else:
            dest.write_bytes(source)
            print(f"COPIATO {rel}")
    if check and bad:
        print(f"FAIL: {len(bad)} copie non allineate a scripts/validator_common.py "
              "(eseguire python3 scripts/sync_common.py)")
        return 1
    print("PASS" if check else "fatto")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
