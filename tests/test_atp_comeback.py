#!/usr/bin/env python3
"""Tests pieza 53: remontadas ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_comeback.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["cutoff"]=="20260525" and m["set_down_obs"]==30909
    assert abs(m["league_rate"]-0.1966)<0.001
    assert m["down_0_2"]["n"]==3929 and m["down_0_2"]["rate"]<0.08
    assert "no calculable" in m["pivot_label"]
    g=D["by_gap"]; assert g[0]["rate"]>0.33 and g[-1]["rate"]<0.10
    assert all(g[i]["rate"]>g[i+1]["rate"] for i in range(len(g)-1))
    f={r["group"]:r for r in D["by_first_set"]}
    assert f["Primer set en tiebreak (7-6)"]["rate"]>f["Primer set sin tiebreak"]["rate"]+0.04
    assert sum(r["n"] for r in D["by_format"])==30909
    top=D["players"][0]; assert top["player"]=="Novak Djokovic" and top["comebacks"]==73
    print("OK test_atp_comeback")
if __name__=="__main__": main()
