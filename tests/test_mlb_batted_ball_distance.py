#!/usr/bin/env python3
"""Tests pieza 143: distancia batazo MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_batted_ball_distance.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123420 and m["rows_cache"]==124611
    assert abs(m["overall"]["dist_mean"]-166.7)<0.2
    assert abs(m["hr_distance"]["dist_mean"]-396.5)<0.5
    assert m["plate_xz_present"]==124551
    p=D["persistence"]
    assert p["batter_dist"]["players"]==70 and abs(p["batter_dist"]["r"]-0.724)<0.01
    assert p["batter_dist"]["r"]>p["batter_air_dist"]["r"]
    assert sum(x["n"] for x in D["by_bb"])==123420
    assert D["parks"][0]["team"]=="CIN"
    print("OK test_mlb_batted_ball_distance")
if __name__=="__main__": main()
