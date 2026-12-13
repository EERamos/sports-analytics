#!/usr/bin/env python3
"""Tests pieza 238: caída por diferencial con control de origen (JSON)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_score_bands_origin.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["punts_analyzed"]==11944 and D["meta"]["hang_time_columns"]==[]
    assert sum(x["n"] for x in D["by_band"])==11944
    b={x["band"]:x for x in D["by_band"]}
    assert b["≤−15"]["final_resid"]==-1.8 and b["≥+15"]["final_resid"]==0.17
    c={x["origin"]:x for x in D["contrasts"]}
    assert c["Medio · 51–70"]["final_resid_win_minus_lose"]==2.35
    assert c["Pin · origen ≤50"]["landing_resid_win_minus_lose"]==-0.03
    print("OK test_nfl_punt_landing_score_bands_origin")
if __name__=="__main__": main()
