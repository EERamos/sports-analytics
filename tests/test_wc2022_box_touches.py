#!/usr/bin/env python3
"""Tests pieza 100: toques en el área WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_box_touches.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["possessions"]==11080 and m["box_possessions"]==2438
    assert m["touch_events"]==6187 and abs(m["box_xg"]-141.9)<0.01
    g={x["group"]:x for x in D["groups"]}
    assert g["Toca el área"]["xg_per_poss"]>10*g["Último tercio sin área"]["xg_per_poss"]
    assert sum(x["n"] for x in D["groups"])==11080
    z={x["group"]:x for x in D["zones"]}
    assert z["Central (y 30-50)"]["xg_per_poss"]>z["Banda del área"]["xg_per_poss"]
    assert D["teams"][0]["team"]=="Germany"
    assert D["players"][0]["events"]==137
    print("OK test_wc2022_box_touches")
if __name__=="__main__": main()
