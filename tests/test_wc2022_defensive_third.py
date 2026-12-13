#!/usr/bin/env python3
"""Tests pieza 108: salida tercio propio WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_defensive_third.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["def_passes"]==15454 and m["errors"]==2883
    g={x["group"]:x for x in D["groups"]}
    assert g["Tercio propio bajo presión"]["complete_pct"]<g["Tercio propio sin presión"]["complete_pct"]-0.15
    assert g["Tercio propio x<20"]["complete_pct"]<g["Tercio propio x 20-40"]["complete_pct"]
    e={x["group"]:x for x in D["error_groups"]}
    assert e["Dispossessed (x<40)"]["xg15_per_error"]>4*e["Pase no completado (x<40)"]["xg15_per_error"]
    assert D["teams"][0]["team"]=="United States"
    print("OK test_wc2022_defensive_third")
if __name__=="__main__": main()
