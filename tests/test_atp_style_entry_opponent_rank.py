#!/usr/bin/env python3
"""Tests pieza 277: huella entrada x ranking del rival (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_entry_opponent_rank.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["matches"]==27055 and D["meta"]["tourney_date_max"]=="20260525"
    assert D["meta"]["absent_cells"]==[] and D["meta"]["small_cells"]==1
    assert D["meta"]["excluded"]["sin_ranking_rival"]==284
    c={x["entry"]:x for x in D["contrasts"]}
    assert c["Q"]["hold_gap_top10_pp"]==-3.23 and c["Q"]["hold_gap_101p_pp"]==-2.47
    assert c["WC"]["hold_gap_top10_pp"]==-1.98 and c["WC"]["hold_gap_101p_pp"]==-4.68
    assert c["WC"]["hold_interaction_top10_menos_101p_pp"]==2.7
    assert c["LL"]["hold_gap_top10_pp"]==-6.73 and c["LL"]["n_top10"]==111
    assert len(D["cells"])==16
    print("OK test_atp_style_entry_opponent_rank")
if __name__=="__main__": main()
