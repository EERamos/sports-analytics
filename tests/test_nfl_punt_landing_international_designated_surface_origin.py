#!/usr/bin/env python3
"""Tests pieza 374: caída intl designado x superficie (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_international_designated_surface_origin.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["intl_n"]==197 and m["intl_games"]==24
    assert m["intl_surface_counts"]=={"grass":110,"sin_dato":87}
    assert m["intl_designated_surface_counts"]["0_artificial"]==0
    assert m["intl_designated_surface_counts"]["1_artificial"]==0
    c={(x["designated_away"],x["surface"]):x for x in D["surface_contrasts"]}
    assert c[(0,"grass")]["final_intl_menos_home"]==0.31 and c[(0,"grass")]["n_intl"]==50
    assert c[(1,"grass")]["final_intl_menos_home"]==-3.34 and c[(1,"grass")]["n_intl"]==60
    assert c[(0,"sin_dato")]["final_intl_menos_home"]==-4.92
    assert c[(1,"sin_dato")]["final_intl_menos_home"]==-6.8
    d={x["surface"]:x for x in D["designated_did"]}
    assert d["grass"]["final_did"]==-3.65 and d["sin_dato"]["final_did"]==-1.88
    print("OK test_nfl_punt_landing_international_designated_surface_origin")
if __name__=="__main__": main()
