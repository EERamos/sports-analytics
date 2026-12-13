#!/usr/bin/env python3
"""Tests pieza 265: huella entrada x mano (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_entry_handedness.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["matches"]==26904
    assert D["meta"]["tourney_date_max"]=="20260525"
    assert D["meta"]["hand_counts"]=={"R":45671,"L":7345}
    assert D["meta"]["absent_cells"]==[]
    c={(x["entry"],x["hand"]):x for x in D["cells"]}
    assert len(c)==8
    assert c[("Q","L")]["hold_pct_gap_vs_direct_pp"]==-1.89
    assert c[("Q","R")]["hold_pct_gap_vs_direct_pp"]==-3.59
    assert c[("WC","L")]["hold_pct_gap_vs_direct_pp"]==-4.65
    assert c[("LL","L")]["player_matches"]==131 and c[("LL","L")]["small_cell"] is True
    k={x["entry"]:x for x in D["contrasts"]}
    assert k["Q"]["hold_interaction_zurdo_menos_diestro_pp"]==1.7
    assert k["WC"]["hold_interaction_zurdo_menos_diestro_pp"]==-1.23
    assert k["WC"]["hold_gap_solo_dura_zurdo_pp"]==-5.11
    print("OK test_atp_style_entry_handedness")
if __name__=="__main__": main()
