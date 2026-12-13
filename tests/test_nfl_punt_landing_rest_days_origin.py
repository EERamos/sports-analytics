#!/usr/bin/env python3
"""Tests pieza 294: descanso proxy x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_rest_days_origin.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["pbp_columns"]==372 and D["meta"]["rest_columns_found"]==[]
    assert D["meta"]["punts_analyzed"]==9833 and D["meta"]["small_cells"]==1
    assert sum(x["n"] for x in D["cells"])==9833
    b={x["slot"]:x for x in D["by_slot"]}
    assert b["corto"]["final_resid"]==-0.75 and b["largo"]["final_resid"]==0.24
    k={x["slot"]:x for x in D["contrasts"]}
    assert k["corto"]["final_medio"]==-1.06 and k["largo"]["final_pin"]==2.13
    print("OK test_nfl_punt_landing_rest_days_origin")
if __name__=="__main__": main()
