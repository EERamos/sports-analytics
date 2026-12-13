#!/usr/bin/env python3
"""Tests pieza 151: velocidad x ubicación MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_speed_location.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["bip"]==123165 and D["meta"]["heart"]["n"]==16291
    c={x["group"]:x for x in D["cells"]}
    slow=c["Recta <90 · Corazón middle-middle"]; fast=c["Recta 97+ · Corazón middle-middle"]
    assert slow["hr_pct"]>fast["hr_pct"]>0.05
    assert c["Rompiente <85 · Corazón middle-middle"]["hr_pct"]>slow["hr_pct"]
    loc={x["group"]:x for x in D["by_loc"]}
    assert loc["Corazón middle-middle"]["xwoba"]>loc["Zona (no corazón)"]["xwoba"]>loc["Fuera de zona"]["xwoba"]
    print("OK test_mlb_speed_location")
if __name__=="__main__": main()
