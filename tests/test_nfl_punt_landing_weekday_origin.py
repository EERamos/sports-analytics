#!/usr/bin/env python3
"""Tests pieza 290: caída día de semana x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_weekday_origin.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["punts_analyzed"]==10469 and D["meta"]["small_cells"]==1
    assert D["meta"]["weekday_columns_found"]==[]
    assert D["meta"]["start_time_date_mismatch_punts"]==0
    s={x["slot"]:x for x in D["by_slot"]}
    assert s["jueves"]["final_resid"]==-0.86 and s["lunes"]["final_resid"]==0.67
    assert s["domingo"]["n"]==8629
    k={x["slot"]:x for x in D["contrasts"]}
    assert k["jueves"]["final_bombazo"]==-1.05 and k["lunes"]["final_pin"]==2.63
    assert len(D["cells"])==12
    print("OK test_nfl_punt_landing_weekday_origin")
if __name__=="__main__": main()
