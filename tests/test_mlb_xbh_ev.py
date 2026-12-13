#!/usr/bin/env python3
"""Tests pieza 127: XBH por EV MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_xbh_ev.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123430
    assert abs(m["overall"]["xbh_rate"]-0.1112)<0.001
    b={x["group"]:x for x in D["bands"]}
    assert sum(x["n"] for x in D["bands"])==123430
    assert b["EV <80"]["xbh_rate"]<0.02 and b["110+"]["xbh_rate"]>0.45
    rates=[x["xbh_rate"] for x in D["bands"]]
    assert rates==sorted(rates)  # monotono por banda EV
    p=m["persistence"]
    assert p["ev_r"]>p["xbh_r"]>p["xbh_hard_r"]>p["xbh_soft_r"]
    assert D["batters"][0]["player"].startswith("Murakami")
    print("OK test_mlb_xbh_ev")
if __name__=="__main__": main()
