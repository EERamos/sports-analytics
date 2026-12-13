#!/usr/bin/env python3
"""Tests pieza 242: caída viento x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_wind_origin.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["punts_analyzed"]==11944 and D["meta"]["hang_time_columns"]==[]
    assert D["meta"]["outdoor_wind_known"]==6474 and D["meta"]["indoor_n"]==3566
    c={x["group"]:x for x in D["contrasts"]}
    assert c["Pin · origen ≤50"]["final_resid_windy_minus_calm"]==3.25
    assert c["Bombazo · 71+"]["final_resid_windy_minus_calm"]==0.73
    m={x["group"]:x for x in D["missing_wind"]}
    assert m["2026 · outdoors"]["wind_missing_pct"]==0.6564
    print("OK test_nfl_punt_landing_wind_origin")
if __name__=="__main__": main()
