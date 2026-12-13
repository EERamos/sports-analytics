#!/usr/bin/env python3
"""Tests pieza 262: caída divisional x origen, pivote altitud (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_division_origin.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["pbp_columns"]==372
    assert D["meta"]["altitude_columns_found"]==[]
    assert D["meta"]["punts_analyzed"]==11944
    assert D["meta"]["div_counts"]=={"nodiv":7754,"div":4190}
    assert sum(x["n"] for x in D["cells"])==11944 and len(D["cells"])==6
    k={x["origin"]:x for x in D["contrasts"]}
    assert k["pin"]["final_resid_div_menos_nodiv"]==-0.79
    assert k["medio"]["final_resid_div_menos_nodiv"]==-0.29
    assert k["bombazo"]["final_resid_div_menos_nodiv"]==0.37
    assert D["interaction"]["final_resid_interaction"]==1.16
    print("OK test_nfl_punt_landing_division_origin")
if __name__=="__main__": main()
