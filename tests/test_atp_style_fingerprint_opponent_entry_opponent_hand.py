#!/usr/bin/env python3
"""Tests pieza 337: huella entrada del rival x mano del rival (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_opponent_entry_opponent_hand.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==27055 and m["tourney_date_max"]=="20260525"
    assert m["small_cells"]==1 and m["surface_small_cells"]==7
    assert m["absent_cells"]==[]
    c={(x["entry"],x["cohort"]):x for x in D["cells"]}
    assert len(c)==8
    assert c[("Q","R")]["hold_pct_gap_vs_direct_pp"]==2.58
    assert c[("Q","L")]["hold_pct_gap_vs_direct_pp"]==1.14
    assert c[("WC","R")]["hold_pct_gap_vs_direct_pp"]==3.62
    assert c[("WC","L")]["hold_pct_gap_vs_direct_pp"]==3.01
    assert c[("LL","L")]["player_matches"]==131 and c[("LL","L")]["small_cell"] is True
    con={x["entry"]:x for x in D["contrasts"]}
    assert con["Q"]["hold_interaction_L_menos_R_pp"]==-1.44
    assert con["WC"]["hold_interaction_L_menos_R_pp"]==-0.61
    assert D["opponent_contrast"]["hold_directa_L_menos_R_pp"]==0.3
    print("OK test_atp_style_fingerprint_opponent_entry_opponent_hand")
if __name__=="__main__": main()
