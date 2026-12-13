#!/usr/bin/env python3
"""Tests pieza 250: caída precipitación textual x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_precip_origin.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["punts_analyzed"]==11944 and D["meta"]["pbp_columns"]==372
    assert D["meta"]["precip_or_hang_columns"]==[]
    b={x["precip_cat"]:x for x in D["by_precip"]}
    assert b["lluvia"]["n"]==718 and b["lluvia"]["final_resid_gap_vs_dry"]==-0.05
    assert b["nieve"]["n"]==82 and b["nieve"]["final_resid_gap_vs_dry"]==5.6
    assert b["nieve"]["small_cell"] is True
    c=D["contrasts"]
    assert c[0]["final_resid_lluvia_menos_seco"]==0.94
    assert c[1]["final_resid_lluvia_menos_seco"]==-0.04
    assert c[2]["final_resid_lluvia_menos_seco"]==-0.58
    print("OK test_nfl_punt_landing_precip_origin")
if __name__=="__main__": main()
