#!/usr/bin/env python3
"""Tests pieza 70: goal-line NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_goal_line.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["plays"]==5414 and m["ftn_plays"]==4326
    assert "Sin personnel" in m["limit_label"]
    t={x["key"]:x for x in D["by_type"]}
    assert t["run"]["n"]+t["pass"]["n"]==5414
    assert t["run"]["epa"]>0.1>t["pass"]["epa"]
    assert t["run"]["td_pct"]>t["pass"]["td_pct"]
    assert t["pass"]["turnover_pct"]>1.8*t["run"]["turnover_pct"]
    y={(x["yardline"],x["key"]):x for x in D["by_yard"]}
    assert y[(3,"pass")]["td_pct"]>y[(3,"run")]["td_pct"]
    assert y[(3,"run")]["epa"]>y[(3,"pass")]["epa"]
    s={x["group"]:x for x in D["subtypes"]}
    assert s["QB sneak (FTN)"]["epa"]>0.45
    assert s["Play-action (FTN)"]["epa"]>s["Pase sin play-action (FTN)"]["epa"]
    assert D["teams"][0]["team"]=="PHI" and D["teams"][0]["run_share"]>0.75
    f={x["yardline"]:x for x in D["fourth_down"]}
    assert f[1]["go_pct"]>0.9>f[3]["go_pct"]
    print("OK test_nfl_goal_line")
if __name__=="__main__": main()
