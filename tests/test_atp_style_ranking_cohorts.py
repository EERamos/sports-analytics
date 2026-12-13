#!/usr/bin/env python3
"""Tests pieza 205: huella por ranking (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_ranking_cohorts.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches_hard"]==15714 and m["excluded"]["sin_ranking"]==324
    assert sum(x["matches"] for x in D["league"])==2*15714
    holds=[x["hold_pct"] for x in D["league"]]
    assert holds==sorted(holds,reverse=True) and holds[0]==0.8658 and holds[-1]==0.7654
    g={x["key"]:x for x in D["gaps"]}; assert g["hold_pct"]["gap_pp"]==10.04
    assert D["players_top10"][0]["name"]=="Novak Djokovic"
    print("OK test_atp_style_ranking_cohorts")
if __name__=="__main__": main()
