#!/usr/bin/env python3
"""Tests pieza 99: campo opuesto MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_opposite_field.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123369 and m["opp_singles"]==6759
    assert sum(x["n"] for x in D["sectors"])==123369
    sec={x["group"]:x for x in D["sectors"]}
    assert sec["Centro"]["xwoba"]>sec["Pull"]["xwoba"]>sec["Opuesto"]["xwoba"]
    cnt={x["group"]:x for x in D["by_count"]}
    assert cnt["Dos strikes (sin 3-2)"]["opp_singles_per100_bip"]>cnt["Favorable (2-0/3-0/3-1)"]["opp_singles_per100_bip"]+2
    assert sum(x["n"] for x in D["opp_single_bb_mix"])==6759
    assert D["batters"][0]["batter"]=="Bichette, Bo"
    print("OK test_mlb_opposite_field")
if __name__=="__main__": main()
