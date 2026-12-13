#!/usr/bin/env python3
"""Tests pieza 167: movimiento pfx y daño BIP MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_movement.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["rows_total"]==124611 and m["pfx_present"]==124551
    assert len(D["by_type_quartile"])==32
    fam={(x["family"],x["quartile"]):x for x in D["by_family_quartile"]}
    assert fam[("Rompiente",4)]["xwoba"]<fam[("Rompiente",1)]["xwoba"]-0.02
    assert fam[("Recta",4)]["hr_pct"]>fam[("Recta",1)]["hr_pct"]
    print("OK test_mlb_pitch_movement")
if __name__=="__main__": main()
