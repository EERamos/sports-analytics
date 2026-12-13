#!/usr/bin/env python3
"""Tests pieza 154: profundidad x cobertura proxy NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_target_depth_coverage.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["targets"]==80473
    b={x["group"]:x for x in D["by_band"]}
    assert sum(x["n"] for x in D["by_band"])==80473
    assert b["Profundo (20+)"]["contested_pct"]>b["Corto (0–9)"]["contested_pct"]>b["Detrás de línea (<0)"]["contested_pct"]
    c={x["group"]:x for x in D["depth_x_contested"]}
    assert c["Profundo (20+) · Disputado (proxy)"]["epa"]>0>c["Corto (0–9) · Disputado (proxy)"]["epa"]
    assert c["Corto (0–9) · Libre (proxy)"]["epa"]>c["Corto (0–9) · Disputado (proxy)"]["epa"]
    assert D["receivers"][0]["name"]=="J.Smith-Njigba"
    print("OK test_nfl_target_depth_coverage")
if __name__=="__main__": main()
