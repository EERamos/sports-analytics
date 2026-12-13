#!/usr/bin/env python3
"""Tests pieza 39: jonrones/parques MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_hr_parks.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123430 and m["hr"]==5570 and m["parks"]==30
    assert m["inside_park_excluded_dist"]==4
    assert abs(m["mean_dist"]-396.7)<0.2 and abs(m["corr_obs_exp_dist_resid"])<0.1
    parks={p["park"]:p for p in D["parks"]}
    assert D["parks"][0]["park"]=="ATH" and parks["ATH"]["obs_exp"]>1.25
    assert parks["HOU"]["mean_dist"]<385 and parks["HOU"]["dist_resid_ft"]<-8
    assert parks["COL"]["mean_dist"]>410 and parks["COL"]["dist_resid_ft"]>15
    assert abs(parks["COL"]["obs_exp"]-1.02)<0.03
    assert D["parks"][-1]["park"]=="STL" and parks["STL"]["obs_exp"]<0.75
    assert sum(p["hr"] for p in D["parks"])==5570
    dirs={d["group"]:d for d in D["directions"]}
    assert dirs["jalado"]["hr_per_100bip"]>dirs["centro"]["hr_per_100bip"]>dirs["opuesto"]["hr_per_100bip"]
    assert dirs["centro"]["mean_dist"]>dirs["jalado"]["mean_dist"]
    assert D["longest"][0]["dist"]==474
    print("OK test_mlb_hr_parks")
if __name__=="__main__": main()
