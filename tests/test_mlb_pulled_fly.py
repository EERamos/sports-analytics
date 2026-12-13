#!/usr/bin/env python3
"""Tests pieza 87: fly jalado MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pulled_fly.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["flies"]==33237 and m["bip_with_ev"]==123430
    s={x["sector"]:x for x in D["by_sector"]}
    assert sum(x["n"] for x in D["by_sector"])==33237
    assert s["Jalado"]["xwoba"]>s["Centro"]["xwoba"]>s["Opuesto"]["xwoba"]
    assert s["Jalado"]["hr_pct"]>0.35
    assert D["temporal"]["batters"]==135
    assert D["temporal"]["metrics"]["pulled_share"]["r"]>0.55
    assert D["pitchers_persistence"]["pulled_share"]["r"]<0.2
    assert D["batters"][0]["batter"]=="Paredes, Isaac"
    print("OK test_mlb_pulled_fly")
if __name__=="__main__": main()
