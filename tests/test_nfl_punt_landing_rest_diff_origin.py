#!/usr/bin/env python3
"""Tests pieza 298: caída por diferencial de descanso × origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_rest_diff_origin.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["pbp_columns"]==372 and D["meta"]["rest_columns_found"]==[]
    assert D["meta"]["punts_analyzed"]==9833 and D["meta"]["parejo_base_n"]==6027
    assert D["meta"]["small_cells"]==0 and len(D["cells"])==15
    assert sum(x["n"] for x in D["cells"])==9833
    c={x["slot"]:x for x in D["contrasts"]}
    assert c["desv_fuerte"]["final_pin"]==3.35 and c["vent_fuerte"]["final_pin"]==2.27
    assert c["desv_fuerte"]["final_medio"]==-1.12
    b={x["slot"]:x for x in D["by_slot"]}
    assert b["desv"]["final_resid"]==-0.72 and b["parejo"]["n"]==6027
    print("OK test_nfl_punt_landing_rest_diff_origin")
if __name__=="__main__": main()
