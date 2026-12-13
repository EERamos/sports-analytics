#!/usr/bin/env python3
"""Tests pieza 193: huella ATP por altura (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_height_cohorts.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches_hard"]==15657 and m["qualified_players"]==315
    lg={x["cohort"]:x for x in D["league"]}
    assert lg["196+"]["ace_pct"]==0.1394 and lg["196+"]["hold_pct"]==0.8507 and lg["196+"]["return_won_pct"]==0.3463
    assert lg["<180"]["ace_pct"]==0.0458 and lg["<180"]["hold_pct"]==0.7455 and lg["<180"]["return_won_pct"]==0.369
    aces=[x["ace_pct"] for x in D["league"]]; assert aces==sorted(aces)
    corr={x["key"]:x["r"] for x in D["correlations"]}
    assert corr["ace_pct"]==0.697 and corr["return_won_pct"]==-0.323 and corr["hold_pct"]==0.584
    assert D["players"][0]["name"]=="Reilly Opelka" and D["players"][0]["height_cm"]==211.0
    print("OK test_atp_style_height_cohorts")
if __name__=="__main__": main()
