#!/usr/bin/env python3
"""Tests pieza 402: caída intl designado x línea total x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_international_designated_total_origin.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["intl_n"]==197 and m["intl_games"]==24
    assert m["intl_total_counts"]=={"media":66,"alta":51,"baja":80}
    assert m["absent_cells"]==[] and m["pool_absent_cells"]==[]
    assert m["small_cells"]==18 and m["pool_small_cells"]==6
    assert sum(c["n"] for c in D["pool_totals"])==197
    assert sum(c["n"] for c in D["cells"])==197
    did={c["pool"]:c for c in D["designated_did"]}
    assert did["baja"]["final_did"]==-4.66 and did["media"]["final_did"]==-0.01
    assert did["alta"]["final_did"]==1.3
    pc={(c["designated_away"],c["pool"]):c for c in D["pool_contrasts"]}
    assert pc[(0,"baja")]["final_intl_menos_home"]==1.12
    assert pc[(1,"baja")]["final_intl_menos_home"]==-3.54
    assert pc[(0,"media")]["final_intl_menos_home"]==-5.09
    assert pc[(1,"media")]["final_intl_menos_home"]==-5.1
    print("OK test_nfl_punt_landing_international_designated_total_origin")
if __name__=="__main__": main()
