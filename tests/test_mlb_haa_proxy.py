#!/usr/bin/env python3
"""Tests pieza 175: HAA proxy MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_haa_proxy.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["rows_total"]==124611 and m["vx_vy_vz_present"]==124551
    assert m["bip_used"]==123869
    t={x["type"]:x for x in D["type_means"]}
    assert t["ST"]["abs_haa_mean"]>t["SI"]["abs_haa_mean"]
    fam={(x["family"],x["quartile"]):x for x in D["by_family_quartile"]}
    assert fam[("Recta",4)]["xwoba"]<fam[("Recta",1)]["xwoba"]
    assert fam[("Rompiente",4)]["xwoba"]<fam[("Rompiente",1)]["xwoba"]
    assert fam[("Cambio",4)]["xwoba"]>fam[("Cambio",1)]["xwoba"]
    h={x["group"]:x for x in D["by_hand"]}
    assert h["LHP contra LHB"]["xwoba"]<h["RHP contra LHB"]["xwoba"]
    print("OK test_mlb_haa_proxy")
if __name__=="__main__": main()
