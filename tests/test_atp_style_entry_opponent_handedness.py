#!/usr/bin/env python3
"""Tests pieza 289: entrada x mano del rival (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_entry_opponent_handedness.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["matches"]==27055 and D["meta"]["small_cells"]==1
    assert D["meta"]["cohort_counts"]=={"R":45822,"L":7336}
    assert D["meta"]["excluded"]["sin_mano_rival_RL"]==157
    c={(x["entry"],x["cohort"]):x for x in D["cells"]}
    assert len(c)==8 and c[("WC","L")]["hold_pct_gap_vs_direct_pp"]==-5.09
    assert c[("Q","L")]["hold_pct_gap_vs_direct_pp"]==-3.5
    k={x["entry"]:x for x in D["contrasts"]}
    assert k["WC"]["hold_interaction_L_menos_R_pp"]==-1.76
    assert k["LL"]["hold_gap_solo_dura_L_pp"]==-6.83
    print("OK test_atp_style_entry_opponent_handedness")
if __name__=="__main__": main()
