#!/usr/bin/env python3
"""Tests pieza 286: caída primetime proxy x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_primetime_origin.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["pbp_columns"]==372 and D["meta"]["primetime_columns_found"]==[]
    assert D["meta"]["start_time_missing_punts"]==0
    assert D["meta"]["punts_analyzed"]==10469
    assert D["meta"]["reg_prime_2021_2025"]==2159 and D["meta"]["reg_no_2021_2025"]==8310
    assert len(D["cells"])==6 and D["meta"]["small_cells"]==0
    k={x["origin"]:x for x in D["contrasts"]}
    assert k["medio"]["landing_prime_menos_no"]==0.75 and k["medio"]["final_prime_menos_no"]==-0.03
    assert k["bombazo"]["landing_prime_menos_no"]==0.83
    assert D["interaction"]["final_interaction"]==-0.02
    assert D["interaction"]["landing_interaction"]==0.8
    print("OK test_nfl_punt_landing_primetime_origin")
if __name__=="__main__": main()
