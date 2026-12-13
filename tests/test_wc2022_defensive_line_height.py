#!/usr/bin/env python3
"""Tests pieza 144: línea defensiva WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_defensive_line_height.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==64 and m["shots"]==1430
    assert m["pass_freeze_frames"]==0 and m["offside_passes"]==224
    assert abs(m["overall"]["height_mean"]-9.6)<0.05
    by={x["group"]:x for x in D["by_height"]}
    assert by["Hundida <10"]["n"]==786 and abs(by["Hundida <10"]["xg_per_shot"]-0.1229)<0.001
    assert by["Adelantada 15+"]["xg_per_shot"]<by["Hundida <10"]["xg_per_shot"]
    assert sum(x["n"] for x in D["by_height"])==1430
    assert D["defending_teams"][0]["defending"]=="Portugal"
    assert m["correlations"]["height_vs_shooter_x"]<-0.7
    print("OK test_wc2022_defensive_line_height")
if __name__=="__main__": main()
