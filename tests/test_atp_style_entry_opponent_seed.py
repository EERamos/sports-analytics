#!/usr/bin/env python3
"""Tests pieza 293: entrada x siembra del rival (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_entry_opponent_seed.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["matches"]==27055 and D["meta"]["tourney_date_max"]=="20260525"
    assert len(D["cells"])==20 and D["meta"]["small_cells"]==6 and not D["meta"]["absent_cells"]
    c={(x["entry"],x["cohort"]):x for x in D["cells"]}
    assert c[("WC","1_4")]["hold_pct_gap_vs_direct_pp"]==-1.73
    assert c[("Q","sin")]["hold_pct_gap_vs_direct_pp"]==-3.17
    k={x["entry"]:x for x in D["contrasts"]}
    assert k["WC"]["hold_interaction_1_4_menos_sin_pp"]==2.29
    assert k["Q"]["hold_interaction_1_4_menos_sin_pp"]==0.89
    print("OK test_atp_style_entry_opponent_seed")
if __name__=="__main__": main()
