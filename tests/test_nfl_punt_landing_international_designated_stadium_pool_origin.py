#!/usr/bin/env python3
"""Tests pieza 390: caída intl designado x pool de estadio x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_international_designated_stadium_pool_origin.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["intl_n"]==197 and m["intl_games"]==24
    assert m["intl_pool_counts"]=={"tottenham":87,"wembley":36,"frankfurt":22,"resto":52}
    assert m["intl_designated_pool_counts"]["0_frankfurt"]==10
    assert m["intl_designated_pool_counts"]["1_frankfurt"]==12
    assert len(m["absent_cells"])==2 and m["pool_absent_cells"]==[]
    pc={(x["designated_away"],x["pool"]):x for x in D["pool_contrasts"]}
    assert pc[(0,"frankfurt")]["final_intl_menos_home"]==10.82 and pc[(0,"frankfurt")]["n_intl"]==10
    assert pc[(1,"frankfurt")]["final_intl_menos_home"]==-10.44 and pc[(1,"frankfurt")]["n_intl"]==12
    assert pc[(0,"tottenham")]["final_intl_menos_home"]==-2.68
    assert pc[(1,"tottenham")]["final_intl_menos_home"]==-1.41
    did={x["pool"]:x for x in D["designated_did"]}
    assert did["frankfurt"]["final_did"]==-21.26 and did["tottenham"]["final_did"]==1.27
    assert did["wembley"]["final_did"]==1.6 and did["resto"]["final_did"]==-0.39
    assert sum(x["n"] for x in D["pool_totals"])==197
    print("OK test_nfl_punt_landing_international_designated_stadium_pool_origin")
if __name__=="__main__": main()
