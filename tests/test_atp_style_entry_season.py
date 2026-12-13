#!/usr/bin/env python3
"""Tests pieza 253: huella entrada x temporada (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_entry_season.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["matches"]==27055 and D["meta"]["tourney_date_max"]=="20260525"
    assert len(D["cells"])==16 and D["meta"]["absent_cells"]==[]
    assert len(D["meta"]["hard_only_absent_cells"])==3
    c={x["entry"]:x for x in D["contrasts"]}
    assert c["Q"]["hold_gap_ene_mar_pp"]==-3.85 and c["Q"]["hold_gap_oct_dic_pp"]==-2.17
    assert c["Q"]["hold_interaction_oct_dic_menos_ene_mar_pp"]==1.68
    assert c["WC"]["hold_gap_oct_dic_pp"]==-4.3 and c["LL"]["hold_gap_ene_mar_pp"]==-6.67
    print("OK test_atp_style_entry_season")
if __name__=="__main__": main()
