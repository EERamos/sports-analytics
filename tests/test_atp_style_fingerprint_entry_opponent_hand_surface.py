#!/usr/bin/env python3
"""Tests pieza 333: huella entrada x mano rival x superficie (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_entry_opponent_hand_surface.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==27055 and m["tourney_date_max"]=="20260525"
    assert m["surface_small_cells"]==7 and m["small_cells"]==1
    assert len(D["surface_cells"])==24 and not m["surface_absent_cells"]
    c={(x["entry"],x["surface"]):x for x in D["surface_contrasts"]}
    assert c[("WC","Hard")]["hold_gap_L_pp"]==-5.14 and c[("WC","Hard")]["hold_interaction_L_menos_R_pp"]==-2.22
    assert c[("WC","Clay")]["hold_gap_L_pp"]==-3.55 and c[("WC","Clay")]["hold_interaction_L_menos_R_pp"]==0.02
    assert c[("Q","Hard")]["hold_gap_L_pp"]==-4.41 and c[("Q","Clay")]["hold_interaction_L_menos_R_pp"]==0.7
    assert c[("WC","Grass")]["n_L"]==41 and c[("WC","Grass")]["small_L"]
    # puente 289
    b={x["entry"]:x for x in D["contrasts"]}
    assert b["WC"]["hold_gap_L_pp"]==-5.09 and b["WC"]["hold_gap_R_pp"]==-3.33
    print("OK test_atp_style_fingerprint_entry_opponent_hand_surface")
if __name__=="__main__": main()
