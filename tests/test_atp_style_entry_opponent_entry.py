#!/usr/bin/env python3
"""Tests pieza 297: huella entrada × entrada del rival (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_entry_opponent_entry.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["matches"]==27055 and D["meta"]["small_cells"]==6
    assert len(D["cells"])==16 and D["meta"]["absent_cells"]==[]
    z={(x["entry"],x["cohort"]):x for x in D["cells"]}
    assert z[("WC","Q")]["hold_pct_gap_vs_direct_pp"]==-5.73
    assert z[("WC","directa")]["hold_pct_gap_vs_direct_pp"]==-3.48
    assert z[("Q","directa")]["hold_pct_gap_vs_direct_pp"]==-3.35
    assert z[("LL","LL")]["player_matches"]==30 and z[("LL","LL")]["small_cell"]
    c={x["entry"]:x for x in D["contrasts"]}
    assert c["WC"]["hold_interaction_directa_menos_q_pp"]==2.25
    assert c["Q"]["hold_interaction_directa_menos_q_pp"]==-0.39
    print("OK test_atp_style_entry_opponent_entry")
if __name__=="__main__": main()
