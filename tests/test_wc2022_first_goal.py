#!/usr/bin/env python3
"""Tests pieza 124: primer gol WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_first_goal.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==64 and m["matches_with_goal"]==57 and m["goalless"]==7
    o=m["overall"]; assert (o["win"],o["draw"],o["loss"])==(43,8,6)
    assert abs(o["win_pct"]-0.7544)<0.001 and abs(o["unbeaten_pct"]-0.8947)<0.001
    by={x["group"]:x for x in D["by_minute"]}
    assert by["0–15'"]["win_pct"]<0.60 and by["0–15'"]["loss"]==5  # temprano no blinda
    assert sum(x["n"] for x in D["by_minute"])==57
    st={x["group"]:x for x in D["by_stage"]}
    assert st["Eliminatoria"]["loss"]==0 and abs(m["ko_advanced_pct"]-0.8667)<0.001
    xg={x["group"]:x for x in D["by_xg"]}
    assert xg["Primero y pierde el xG total"]["win_pct"]>0.65
    assert D["teams"][0]["team"]=="Argentina" and D["teams"][0]["scored_first"]==7
    print("OK test_wc2022_first_goal")
if __name__=="__main__": main()
