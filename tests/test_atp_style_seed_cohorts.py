#!/usr/bin/env python3
"""Tests pieza 209: huella por siembra (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_seed_cohorts.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches_hard"]==15884
    assert m["player_matches_by_cohort"]["sin"]==20690
    assert m["player_matches_by_cohort"]["1-4"]==4043
    lg={x["cohort"]:x for x in D["league"]}
    assert lg["1-4"]["hold_pct"]==0.8631 and lg["sin"]["hold_pct"]==0.7817
    assert lg["9-16"]["ace_pct"]>lg["5-8"]["ace_pct"]  # no monótono
    g={x["key"]:x for x in D["gaps"]}
    assert g["hold_pct"]["gap_pp"]==8.14 and g["df_pct"]["gap_pp"]==-0.39
    assert D["players_seeded"][0]["name"]=="Novak Djokovic"
    print("OK test_atp_style_seed_cohorts")
if __name__=="__main__": main()
