#!/usr/bin/env python3
"""Tests pieza 147: zonas del plato MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_hr_ev_plate_zones.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123869 and m["plate_xz_present"]==124551
    grid={x["group"]:x for x in D["grid"]}
    assert abs(grid["Abajo · Adentro"]["hr_pct"]-0.0724)<0.001
    assert grid["Abajo · Adentro"]["hr_pct"]>grid["Abajo · Afuera"]["hr_pct"]
    assert sum(x["n"] for x in D["grid"])==m["inside"]["n"]
    assert m["inside"]["hr_pct"]>m["outside"]["hr_pct"]
    assert D["batters"][0]["name"].startswith("Murakami")
    print("OK test_mlb_hr_ev_plate_zones")
if __name__=="__main__": main()
