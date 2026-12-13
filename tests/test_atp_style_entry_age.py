#!/usr/bin/env python3
"""Tests pieza 257: huella entrada x edad (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_entry_age.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["matches"]==27053 and D["meta"]["tourney_date_max"]=="20260525"
    assert len(D["cells"])==20 and D["meta"]["absent_cells"]==[]
    assert D["meta"]["hard_only_absent_cells"]==[]
    c={x["entry"]:x for x in D["contrasts"]}
    assert c["WC"]["hold_gap_21_24_pp"]==-5.63 and c["WC"]["hold_gap_29_32_pp"]==-1.66
    assert c["WC"]["hold_interaction_29_32_menos_21_24_pp"]==3.97
    assert c["LL"]["hold_gap_33p_pp"]==-8.26 and c["LL"]["n_33p"]==123
    assert c["Q"]["hold_gap_21_24_pp"]==-4.08
    print("OK test_atp_style_entry_age")
if __name__=="__main__": main()
