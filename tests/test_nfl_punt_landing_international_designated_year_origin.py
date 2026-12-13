#!/usr/bin/env python3
"""Tests pieza 398: caída intl designado x año (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_international_designated_year_origin.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["intl_n"]==197 and m["intl_games"]==24
    assert m["small_cells"]==30 and m["pool_small_cells"]==10
    assert m["absent_cells"]==[] and m["pool_absent_cells"]==[]
    assert m["intl_year_counts"]=={"2021":14,"2022":39,"2023":49,"2024":38,"2025":57}
    did={x["pool"]:x for x in D["designated_did"]}
    assert did["2023"]["final_did"]==-9.61 and did["2024"]["final_did"]==5.7
    assert did["2025"]["final_did"]==-1.45 and did["2025"]["n_intl_local"]==28
    pc={(x["designated_away"],x["pool"]):x for x in D["pool_contrasts"]}
    assert pc[(1,"2023")]["final_intl_menos_home"]==-7.55
    assert pc[(0,"2024")]["final_intl_menos_home"]==-7.0
    print("OK test_nfl_punt_landing_international_designated_year_origin")
if __name__=="__main__": main()
