#!/usr/bin/env python3
"""Tests pieza 190: carga equipos especiales NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_special_teams_workload.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["kicker_pairs"]==3211 and m["punter_pairs"]==2829
    assert m["counts"]=={"ko":15773,"punts":11998,"fg":6170,"xp":7007}
    a={x["group"]:x for x in D["by_prev_kicks"]}
    assert a["12+ patadas"]["next_fg_pct"]==0.8496
    assert sum(x["n"] for x in D["by_prev_kicks"])==3211
    assert sum(x["n"] for x in D["by_prev_punts"])==2829
    assert D["rest_x_load"][0]["next_fg_pct"]==0.8049
    assert D["kicker_leaders"][0]["name"]=="J.Bates"
    print("OK test_nfl_special_teams_workload")
if __name__=="__main__": main()
