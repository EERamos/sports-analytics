#!/usr/bin/env python3
"""Tests pieza 152: centros altura x zona WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_cross_height_zone.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["crosses"]==1486 and m["total_passes"]==68515
    assert m["technique_present"]==4
    h={x["group"]:x for x in D["by_height"]}
    assert sum(x["n"] for x in D["by_height"])==1486
    assert h["Raso"]["xg_per_cross"]>h["Bajo"]["xg_per_cross"]>h["Alto"]["xg_per_cross"]
    c={x["group"]:x for x in D["height_x_dest"]}
    assert c["Raso · Área chica"]["xg_per_cross"]>c["Alto · Área chica"]["xg_per_cross"]
    canal={x["group"]:x for x in D["by_canal"]}
    assert canal["Central"]["xg_per_cross"]>canal["Primer palo"]["xg_per_cross"]
    assert D["teams"][0]["name"]=="Germany"
    print("OK test_wc2022_cross_height_zone")
if __name__=="__main__": main()
