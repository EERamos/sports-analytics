#!/usr/bin/env python3
"""Tests pieza 406: caída intl designado x spread x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_international_designated_spread_origin.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["intl_n"]==197 and m["intl_games"]==24
    assert m["intl_spread_counts"]=={"nofav":68,"fav":51,"parejo":78}
    assert m["absent_cells"]==[] and m["pool_absent_cells"]==[]
    assert m["small_cells"]==18 and m["pool_small_cells"]==6
    assert sum(c["n"] for c in D["pool_totals"])==197
    assert sum(c["n"] for c in D["cells"])==197
    did={c["pool"]:c for c in D["designated_did"]}
    assert did["nofav"]["final_did"]==-0.18 and did["parejo"]["final_did"]==-6.33
    assert did["fav"]["final_did"]==4.61
    pc={(c["designated_away"],c["pool"]):c for c in D["pool_contrasts"]}
    assert pc[(0,"parejo")]["final_intl_menos_home"]==1.56
    assert pc[(1,"parejo")]["final_intl_menos_home"]==-4.77
    assert pc[(0,"fav")]["final_intl_menos_home"]==-7.54
    assert pc[(1,"nofav")]["final_intl_menos_home"]==-2.73
    print("OK test_nfl_punt_landing_international_designated_spread_origin")
if __name__=="__main__": main()
