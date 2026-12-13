#!/usr/bin/env python3
"""Tests pieza 114: fuera de bolsa NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_out_of_pocket.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["charted_pass_plays"]==90163
    g={x["group"]:x for x in D["groups"]}
    assert g["Fuera de la bolsa"]["n"]==12966
    assert g["Bootleg proxy: PA + fuera"]["epa"]>g["Fuera sin play-action"]["epa"]+0.2
    assert g["Play-action dentro"]["epa"]>g["Bootleg proxy: PA + fuera"]["epa"]
    assert D["by_year"][0]["out_share"]<D["by_year"][-1]["out_share"]
    assert D["qbs"][0]["qb"]=="L.Jackson" and D["qbs"][0]["season"]==2024
    print("OK test_nfl_out_of_pocket_epa")
if __name__=="__main__": main()
