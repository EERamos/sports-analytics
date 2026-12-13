#!/usr/bin/env python3
"""Tests pieza 163: spin y daño BIP MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_spin_damage.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["rows_total"]==124611 and m["spin_present"]==124356
    assert len(D["by_type_quartile"])==32
    fam={(x["family"],x["quartile"]):x for x in D["by_family_quartile"]}
    assert fam[("Recta",4)]["xwoba"]<fam[("Recta",1)]["xwoba"]
    assert fam[("Cambio",4)]["xwoba"]>fam[("Cambio",1)]["xwoba"]
    print("OK test_mlb_spin_damage")
if __name__=="__main__": main()
