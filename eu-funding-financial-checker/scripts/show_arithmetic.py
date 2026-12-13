#!/usr/bin/env python3
"""Mostra l'aritmetica di una scheda di eu-funding-financial-checker: per ogni operazione la formula, gli operandi con il
valore come scritto o detto, il loro stato e la fonte, e il risultato ricalcolato. Solo libreria standard.

Uso (dalla cartella della skill): python3 scripts/show_arithmetic.py scheda.json

Lo script prima valida la scheda con validate_financial_checker.py e, se non è valida, stampa gli errori ed esce con 1.
Non aggiunge tassi, costanti o importi: usa soltanto i valori dichiarati o letti già nella scheda. Il risultato è
aritmetica sui valori indicati, non un contributo spettante né un importo che l'autorità riconoscerà."""
import json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validate_financial_checker as vf  # noqa: E402

SIMBOLI = {"somma": " + ", "differenza": " - ", "prodotto": " × ", "rapporto": " / "}
AVVERTENZA = "aritmetica sui valori indicati, non un contributo spettante"


def fmt(n):
    return f"{n:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".") if isinstance(n, (int, float)) else str(n)


def lines(doc):
    """Righe di testo che mostrano ogni operazione (la scheda deve essere valida)."""
    valori = {}
    for coll in ("parametri", "voci"):
        for v in doc.get(coll) or []:
            if isinstance(v, dict) and isinstance(v.get("id"), str):
                valori[v["id"]] = v
    out = []
    for a in doc.get("aritmetica") or []:
        ops = a["operandi"]
        formula = SIMBOLI[a["operazione"]].join(ops)
        out.append(f"{a['id']}: {formula} = {fmt(a['risultato'])} ({AVVERTENZA})")
        for x in ops:
            v = valori.get(x)
            if v is None:
                out.append(f"  {x}: risultato dell'operazione {x}")
                continue
            scritto = v.get("valore") if "valore" in v else v.get("importo")
            unita = "%" if v.get("unita") == "percentuale" else v.get("unita")
            fonte = v.get("source_ref") or v.get("note")
            out.append(f"  {x}: {fmt(v.get('numero'))} {unita} — «{scritto}» — {v.get('status')} — {fonte}")
        out.append(f"  descrizione: {a['descrizione']}")
    if not out:
        out.append("nessuna operazione nella scheda")
    return out


def main(argv):
    if len(argv) != 2:
        print("Uso: python3 scripts/show_arithmetic.py scheda.json (dalla cartella della skill)")
        return 2
    try:
        doc = json.loads(pathlib.Path(argv[1]).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"ERRORE lettura: {e}")
        return 2
    errs = vf.validate(doc)
    if errs:
        for e in errs:
            print("ERRORE", e)
        print(f"FAIL ({len(errs)} errori): l'aritmetica si mostra solo da una scheda valida")
        return 1
    print("\n".join(lines(doc)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
