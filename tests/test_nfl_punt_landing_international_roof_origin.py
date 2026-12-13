#!/usr/bin/env python3
"""Tests pieza 342: caída internacional x techo x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_international_roof_origin.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["punts_analyzed"]==10469 and m["intl_n"]==197 and m["intl_games"]==24
    assert m["intl_roof_counts"]=={"outdoors":185,"dome":5,"closed":7}
    assert len(m["absent_cells"])==9
    rc={x["roof"]:x for x in D["roof_contrasts"]}
    assert rc["outdoors"]["final_intl_menos_home"]==-3.41 and rc["outdoors"]["n_intl"]==185
    assert rc["closed"]["n_intl"]==7 and rc["dome"]["n_intl"]==5
    con={(x["roof"],x["origin"]):x for x in D["contrasts"]}
    assert con[("outdoors","pin")]["final_intl_menos_home"]==-7.62
    assert con[("outdoors","pin")]["n_intl"]==32
    did={x["roof"]:x for x in D["did_total"]}
    assert did["closed"]["final_did"]==2.49 and did["dome"]["final_did"]==-3.01
    print("OK test_nfl_punt_landing_international_roof_origin")
if __name__=="__main__": main()
