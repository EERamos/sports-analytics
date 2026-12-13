#!/usr/bin/env python3
"""Tests pieza 115: bat speed vs EV MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_bat_speed_ev.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip_with_bat_speed"]==118753
    assert 0.85<m["slope_ev_per_bat_mph"]<0.98 and m["corr_bat_speed_ev"]==0.441
    b={x["group"]:x for x in D["bins"]}
    assert b["80–82 mph"]["ev"]>b["82+ mph"]["ev"]
    assert sum(x["n"] for x in D["bins"])==118753
    q={x["group"]:x for x in D["quadrants"]}
    assert abs(q["Rápido + corto"]["ev"]-q["Rápido + largo"]["ev"])<0.5
    assert q["Rápido + largo"]["hr_rate"]>q["Rápido + corto"]["hr_rate"]
    print("OK test_mlb_bat_speed_ev")
if __name__=="__main__": main()
