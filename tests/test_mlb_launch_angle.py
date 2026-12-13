#!/usr/bin/env python3
"""Tests pieza 35: ángulo/sweet spot MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_launch_angle.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123430 and abs(m["sweet_share"]-0.3534)<0.001
    assert D["sweet_spot"]["bip"]+D["outside_sweet_spot"]["bip"]==123430
    assert D["sweet_spot"]["xwoba"]>3*D["outside_sweet_spot"]["xwoba"]
    assert sum(b["bip"] for b in D["angle_bands_wide"])==123430
    assert sum(b["bip"] for b in D["angle_bands_2deg"])==123430
    wide={b["band"]:b for b in D["angle_bands_wide"]}
    assert wide["8-16"]["xwoba"]>wide["32-40"]["xwoba"]>wide["40+ (elevado)"]["xwoba"]
    assert wide["24-32"]["hr_rate"]>0.20
    peak=max((b for b in D["angle_bands_2deg"] if b["bip"]>1000),key=lambda b:b["xwoba"])
    assert peak["band"]=="12 a 14"
    opt={o["ev_band"]:o for o in D["ev_optima"]}
    assert opt["105+"]["best_angle_band"]=="28 a 32"
    assert opt["90-95"]["best_angle_band"]=="12 a 16"
    assert opt["105+"]["best_xwoba"]>opt["100-105"]["best_xwoba"]>1.2
    assert D["batters_min250"][0]["batter"]=="Kwan, Steven"
    assert 0.15<m["split_half_corr_sweet_share"]<0.4
    print("OK test_mlb_launch_angle")
if __name__=="__main__": main()
