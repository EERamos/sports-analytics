#!/usr/bin/env python3
"""Tests pieza 246: caída temperatura x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_temp_origin.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["punts_analyzed"]==11944 and D["meta"]["hang_time_columns"]==[]
    assert D["meta"]["outdoor_temp_known"]==6474 and D["meta"]["indoor_n"]==3566
    assert len(D["origin_cells"])==15
    c={x["origin"]:x for x in D["contrasts"]}
    assert c["Bombazo · 71+"]["final_resid_cold_minus_warm"]==3.59
    assert c["Pin · origen ≤50"]["final_resid_cold_minus_warm"]==-2.45
    m={(x["year"],x["roof"]):x for x in D["missing_temp"]}
    assert m[(2026,"outdoors")]["temp_missing_pct"]==0.6564
    print("OK test_nfl_punt_landing_temp_origin")
if __name__=="__main__": main()
