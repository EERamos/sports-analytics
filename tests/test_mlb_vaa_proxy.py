#!/usr/bin/env python3
"""Tests pieza 171: VAA proxy MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_vaa_proxy.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["rows_total"]==124611 and m["vx_vy_vz_present"]==124551
    assert m["bip_used"]==123869
    t={x["type"]:x for x in D["type_means"]}
    assert t["FF"]["vaa_mean"]>t["CU"]["vaa_mean"]  # FF mas plano
    fam={(x["family"],x["quartile"]):x for x in D["by_family_quartile"]}
    assert fam[("Recta",4)]["xwoba"]<fam[("Recta",1)]["xwoba"]
    assert fam[("Recta",4)]["plate_z_mean"]>fam[("Recta",1)]["plate_z_mean"]
    assert fam[("Cambio",4)]["xwoba"]>fam[("Cambio",1)]["xwoba"]
    h={x["group"]:x for x in D["ff_height_x_vaa"]}
    assert h["FF baja (plate_z <2.2) · más plana"]["xwoba"]>h["FF baja (plate_z <2.2) · más empinada"]["xwoba"]
    print("OK test_mlb_vaa_proxy")
if __name__=="__main__": main()
