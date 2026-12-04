#!/usr/bin/env python3
"""Standalone verifier for RSI-COST-1 (record-level). Imports no CAIN code."""
from __future__ import annotations

import hashlib
import json
import statistics
import sys
from pathlib import Path

DEVS = [8, 16, 32, 64, 128, 256]
CAPS = [8, 16, 24, 32, 48, 56, 64, 72]
BANKS = ("REDUNDANT", "INDEP")


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    fails = []

    def check(name, cond, detail=""):
        print(("PASS  " if cond else "FAIL  ") + name + (f"  [{detail}]" if detail and not cond else ""))
        if not cond:
            fails.append(name)

    pre = json.loads((root / "PREREGISTRATION.json").read_text())
    salts = json.loads((root / "SALTS.json").read_text())
    check("salt commitment", hashlib.sha256(salts["salt"].encode()).hexdigest() == pre["salt_commitment"])
    rows = [json.loads(l) for l in (root / "ROWS.jsonl").read_text().splitlines() if l.strip()]
    ana = json.loads((root / "ANALYSIS.json").read_text())
    cells = {}
    for r in rows:
        cells.setdefault(f"{r['bank']}|{r['dev']}|{r['cap']}", []).append(r["coverage"])
    bad = [k for k in ana["cells"] if abs(round(statistics.mean(cells[k]), 4) - ana["cells"][k]) > 1e-9]
    check("cells recompute", not bad, str(bad[:3]))

    def price(b):
        ok = [(d + c, d, c) for d in DEVS for c in CAPS if cells.get(f"{b}|{d}|{c}") and statistics.mean(cells[f"{b}|{d}|{c}"]) >= 0.90]
        return min(ok) if ok else None
    pr, pi = price("REDUNDANT"), price("INDEP")
    check("redundant price", ana["prices"]["REDUNDANT"]["cost"] == pr[0], str(pr))
    check("indep price", ana["prices"]["INDEP"]["cost"] == pi[0], str(pi))
    check("H1", ana["verdicts"]["H1_redundant_price_at_most_64"] == ("CONFIRMED" if pr[0] <= 64 else "NEGATIVE"))
    check("H2", ana["verdicts"]["H2_independent_at_least_2x"] == ("CONFIRMED" if pi[0] / pr[0] >= 2 else "NEGATIVE"))
    eq = max(statistics.mean(cells[f"REDUNDANT|{d}|{c}"]) for d, c in [(32, 32), (16, 48), (8, 56)])
    eqi = max(statistics.mean(cells[f"INDEP|{d}|{c}"]) for d, c in [(32, 32), (16, 48), (8, 56)])
    check("H3", ana["verdicts"]["H3_at_equal_cost_redundant_wins"] == ("CONFIRMED" if eq - eqi >= 0.20 else "NEGATIVE"))
    check("verdict", ana["verdict"] == "PRICE_LAW_CONFIRMED", ana["verdict"])

    man = json.loads((root / "MANIFEST.json").read_text())
    for f, h in man["files"].items():
        check("manifest " + f, hashlib.sha256((root / f).read_bytes()).hexdigest() == h)
    leaves = [hashlib.sha256((f + ":" + h).encode()).hexdigest() for f, h in sorted(man["files"].items())]
    while len(leaves) > 1:
        if len(leaves) % 2:
            leaves.append(leaves[-1])
        leaves = [hashlib.sha256((leaves[i] + leaves[i + 1]).encode()).hexdigest() for i in range(0, len(leaves), 2)]
    check("merkle root", (root / "MERKLE_ROOT.txt").read_text().strip() == leaves[0])
    print(f"\n{len(fails)} failure(s)\nRESULT:", "PASS" if not fails else "FAIL")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
