#!/usr/bin/env python3
"""Tests pieza 346: caída internacional x superficie x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_international_surface_origin.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["intl_n"]==197 and m["intl_games"]==24
    assert m["intl_surface_counts"]=={"grass":110,"sin_dato":87}
    assert m["intl_small_cells"]==6
    absent={(x["side"],x["surface"],x["origin"]) for x in m["absent_cells"]}
    assert (1,"artificial","pin") in absent and (1,"artificial","bombazo") in absent
    sc={x["surface"]:x for x in D["surface_contrasts"]}
    assert sc["grass"]["final_intl_menos_home"]==-1.66 and sc["grass"]["n_intl"]==110
    assert sc["sin_dato"]["final_intl_menos_home"]==-5.85 and sc["sin_dato"]["n_intl"]==87
    assert "artificial" not in sc
    assert D["did_total"][0]["final_did"]==-4.19
    pin=[x for x in D["contrasts"] if x["surface"]=="grass" and x["origin"]=="pin"][0]
    assert pin["final_intl_menos_home"]==-3.84 and pin["n_intl"]==21
    print("OK test_nfl_punt_landing_international_surface_origin")
if __name__=="__main__": main()
