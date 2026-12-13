#!/usr/bin/env python3
"""Tests pieza 213: huella por entrada ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_entry_cohorts.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches_hard"]==15884
    assert sum(x["player_matches"] for x in D["league"])==2*15884
    lg={x["cohort"]:x for x in D["league"]}
    assert lg["directa"]["hold_pct"]==0.8081 and lg["LL"]["hold_pct"]==0.7514
    assert lg["PR"]["hold_pct"]==0.7979 and lg["Q"]["player_matches"]==3124
    g={(x["cohort"],x["key"]):x for x in D["gaps"]}
    assert g[("LL","hold_pct")]["gap_pp"]==-5.67
    assert D["players_wc"][0]["name"]=="Andy Murray"
    print("OK test_atp_style_entry_cohorts")
if __name__=="__main__": main()
