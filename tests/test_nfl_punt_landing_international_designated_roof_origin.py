#!/usr/bin/env python3
"""Tests pieza 378: caída intl designado x techo x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_international_designated_roof_origin.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["intl_n"]==197 and m["intl_games"]==24
    assert m["intl_roof_counts"]=={"outdoors":185,"dome":5,"closed":7}
    assert m["intl_designated_roof_counts"]["0_open"]==0 and m["intl_designated_roof_counts"]["1_open"]==0
    rc={(x["designated_away"],x["roof"]):x for x in D["roof_contrasts"]}
    assert rc[(0,"outdoors")]["final_intl_menos_home"]==-2.54 and rc[(0,"outdoors")]["n_intl"]==91
    assert rc[(1,"outdoors")]["final_intl_menos_home"]==-4.23 and rc[(1,"outdoors")]["n_intl"]==94
    assert rc[(0,"closed")]["n_intl"]==1 and rc[(1,"dome")]["n_intl"]==3
    did={x["roof"]:x for x in D["designated_did"]}
    assert did["outdoors"]["final_did"]==-1.69
    assert any(x["roof"]=="open" and x["side"]==1 for x in m["roof_absent_cells"])
    print("OK test_nfl_punt_landing_international_designated_roof_origin")
if __name__=="__main__": main()
