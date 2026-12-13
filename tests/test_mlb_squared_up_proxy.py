#!/usr/bin/env python3
"""Tests pieza 123: squared-up proxy MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_squared_up.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==118753 and abs(m["ratio_median"]-1.272)<0.01
    b={x["group"]:x for x in D["bands"]}
    assert b["1.35+"]["xwoba"]>0.55 and b["Ratio <0.90"]["xwoba"]<0.20
    bs={x["group"]:x for x in D["by_bat_speed"]}
    assert bs["Bat <68 mph"]["ratio"]>bs["80+"]["ratio"]+0.15
    assert bs["80+"]["xwoba"]>bs["Bat <68 mph"]["xwoba"]
    p=m["persistence"]; assert 0.45<p["ratio_r"]<0.65 and p["bat_speed_r"]>0.9
    assert D["batters"][0]["player"]=="Hamilton, David"
    print("OK test_mlb_squared_up_proxy")
if __name__=="__main__": main()
