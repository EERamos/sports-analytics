#!/usr/bin/env python3
"""Tests pieza 62: motion NFL FTN (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_motion.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["plays_charted"]==157316 and m["join_coverage"]==1.0
    assert "NO shift" in m["limit_label"]
    g={x["group"]:x for x in D["groups"]}
    assert g["Todo · con motion"]["epa_adj_context"]>g["Todo · sin motion"]["epa_adj_context"]
    assert g["Pase · play-action + motion"]["epa_adj_context"]>0.04
    assert abs(g["Pase · sin engaño + motion"]["epa_adj_context"]
               -g["Pase · sin engaño sin motion"]["epa_adj_context"])<0.01
    assert D["by_year"][0]["motion_share"]<0.4<D["by_year"][-1]["motion_share"]
    assert D["usage_persistence_r"]>0.7
    assert D["team_season"][0]["team"]=="MIA" and D["team_season"][0]["season"]==2023
    print("OK test_nfl_motion")
if __name__=="__main__": main()
