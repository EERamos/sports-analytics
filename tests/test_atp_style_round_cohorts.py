#!/usr/bin/env python3
"""Tests pieza 217: huella ATP por ronda (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_round_cohorts.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches_hard"]==15882
    assert sum(m["matches_by_round"].values())==15882
    rows={x["cohort"]:x for x in D["league"]}
    assert rows["R128"]["hold_pct"]==0.7899 and rows["F"]["hold_pct"]==0.8256
    assert rows["RR"]["hold_pct"]==0.7928 and rows["F"]["ace_pct"]==0.0958
    g={(x["cohort"],x["key"]):x for x in D["gaps"]}
    assert g[("F","hold_pct")]["gap_pp"]==2.32
    sg={(x["surface"],x["key"]):x for x in D["surface_gaps"]}
    assert sg[("Clay","hold_pct")]["gap_pp"]==0.24
    assert D["players_late"][0]["name"]=="Novak Djokovic"
    print("OK test_atp_style_round_cohorts")
if __name__=="__main__": main()
