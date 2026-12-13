#!/usr/bin/env python3
"""Tests pieza 269: huella entrada x ranking (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_entry_rank.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["matches"]==26791
    assert D["meta"]["tourney_date_max"]=="20260525"
    assert D["meta"]["excluded"]["sin_ranking"]==324
    assert len(D["meta"]["absent_cells"])==1
    assert D["meta"]["absent_cells"][0]["entry"]=="LL"
    c={(x["entry"],x["cohort"]):x for x in D["cells"]}
    assert len(c)==11
    assert c[("Q","101p")]["hold_pct_gap_vs_direct_pp"]==0.52
    assert c[("WC","101p")]["hold_pct_gap_vs_direct_pp"]==0.17
    assert c[("LL","101p")]["hold_pct_gap_vs_direct_pp"]==-1.82
    assert c[("LL","33_100")]["hold_pct_gap_vs_direct_pp"]==-1.42
    assert c[("Q","top32")]["player_matches"]==17 and c[("Q","top32")]["small_cell"] is True
    k={x["entry"]:x for x in D["contrasts"]}
    assert k["LL"]["hold_gap_top32_pp"] is None
    assert k["LL"]["hold_gap_solo_dura_101p_pp"]==-2.15
    print("OK test_atp_style_entry_rank")
if __name__=="__main__": main()
