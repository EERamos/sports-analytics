#!/usr/bin/env python3
"""Tests pieza 136: tiro libre directo/indirecto WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_direct_indirect_fk.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==64 and m["fk_shots"]==285
    k={x["group"]:x for x in D["by_kind"]}
    assert k["Directo"]["n"]==46 and k["Directo"]["goals"]==2
    assert abs(k["Directo"]["conv"]-0.0435)<0.001 and abs(k["Directo"]["xg"]-1.99)<0.05
    assert k["Indirecto"]["n"]==239 and k["Indirecto"]["goals"]==27
    assert abs(k["Indirecto"]["conv"]-0.113)<0.001
    assert k["Directo"]["blocked_pct"]>0.45 and k["Directo"]["wall_mean"]==4.0
    w={x["group"]:x for x in D["by_wall"]}
    assert w["Barrera proxy 5+"]["n"]==16 and w["Barrera proxy 5+"]["goals"]==0
    assert sum(x["n"] for x in D["by_wall"])==46
    assert len(m["direct_goals"])==2
    assert D["teams"][0]["team"]=="Morocco"
    print("OK test_wc2022_direct_indirect_fk")
if __name__=="__main__": main()
