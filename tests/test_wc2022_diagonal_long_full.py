#!/usr/bin/env python3
"""Tests pieza 172: diagonal larga denominador completo (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_diagonal_long_full.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["total_passes"]==68515 and m["diagonal_long"]==1454
    c={x["key"]:x for x in D["comparison"]}
    assert sum(x["n"] for x in c.values())==68515
    assert c["diagonal_larga"]["complete_pct"]==0.5268
    assert c["switch_dy30"]["xt_per_attempt"]>c["diagonal_larga"]["xt_per_attempt"]
    d={x["group"]:x for x in D["by_direction"]}
    assert d["Adelante (Δx ≥10)"]["complete_pct"]<0.5
    assert d["Atrás (Δx ≤−10)"]["complete_pct"]>0.99
    assert d["Atrás (Δx ≤−10)"]["xt_per_attempt"]<0
    assert D["teams"][0]["team"]=="France"
    print("OK test_wc2022_diagonal_long_full")
if __name__=="__main__": main()
