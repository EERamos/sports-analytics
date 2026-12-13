#!/usr/bin/env python3
"""Tests pieza 394: caída intl designado x ventana inicio x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_international_designated_start_window_origin.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["intl_n"]==197 and m["intl_games"]==24
    assert m["intl_window_counts"]=={"manana":180,"resto":17}
    assert m["intl_designated_window_counts"]=={"0_manana":86,"0_resto":8,"1_manana":94,"1_resto":9}
    assert m["absent_cells"]==[] and m["small_cells"]==12 and len(D["cells"])==12
    pc={(x["designated_away"],x["pool"]):x for x in D["pool_contrasts"]}
    assert pc[(0,"manana")]["final_intl_menos_home"]==-1.55 and pc[(1,"manana")]["final_intl_menos_home"]==-3.93
    assert pc[(0,"resto")]["n_intl"]==8 and pc[(1,"resto")]["games_intl"]==3
    did={x["pool"]:x for x in D["designated_did"]}
    assert did["manana"]["final_did"]==-2.38 and did["manana"]["landing_did"]==-0.34
    assert did["resto"]["final_did"]==5.26
    print("OK test_nfl_punt_landing_international_designated_start_window_origin")
if __name__=="__main__": main()
