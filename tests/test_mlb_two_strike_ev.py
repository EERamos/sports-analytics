#!/usr/bin/env python3
"""Tests pieza 111: dos strikes EV MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_two_strike_ev.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123929 and m["ev_drop_2_vs_early"]==-1.15
    g={x["group"]:x for x in D["groups"]}
    assert g["2 strikes"]["ev"]<g["1 strike"]["ev"]<g["0 strikes"]["ev"]
    assert g["2 strikes"]["bat_speed"]<g["Menos de 2 strikes"]["bat_speed"]-1.4
    c={x["group"]:x for x in D["counts"]}
    assert c["3-2"]["ev"]>c["0-2"]["ev"]+3
    assert D["types"][0]["type"]=="FS"
    print("OK test_mlb_two_strike_ev")
if __name__=="__main__": main()
