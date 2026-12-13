#!/usr/bin/env python3
"""Tests pieza 150: blitz x presión NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_blitz_pressure.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["dropbacks"]==94732
    assert "man/zone" in D["meta"]["coverage_fields"]
    c={x["group"]:x for x in D["blitz_x_state"]}
    assert sum(x["n"] for x in D["blitz_x_state"])==94732
    assert c["Blitz 1 · Limpio"]["epa"]>c["Sin blitz · Limpio"]["epa"]>0
    assert c["Blitz 2+ · Sack"]["epa"]<c["Sin blitz · Sack"]["epa"]<-1.3
    pr=D["pressure_by_rush"]
    assert pr[0]["pressure_pct"]<pr[-1]["pressure_pct"]
    assert D["qbs"][0]["name"]=="B.Purdy"
    print("OK test_nfl_blitz_pressure")
if __name__=="__main__": main()
