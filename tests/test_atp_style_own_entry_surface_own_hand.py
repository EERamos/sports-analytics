#!/usr/bin/env python3
"""Tests pieza 345: huella entrada x superficie x mano propia (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_own_entry_surface_own_hand.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==26888 and m["tourney_date_max"]=="20260525"
    assert m["cells_total"]==24 and m["small_cells"]==7 and m["absent_cells"]==[]
    assert m["hand_counts"]=={"R":45643,"L":7341}
    c={(x["own_entry"],x["surface"],x["hand"]):x for x in D["cells"]}
    assert c[("Q","Hard","L")]["hold_pct_gap_vs_propia_directa_pp"]==-1.57
    assert c[("Q","Hard","R")]["hold_pct_gap_vs_propia_directa_pp"]==-3.57
    assert c[("WC","Hard","L")]["hold_pct_gap_vs_propia_directa_pp"]==-5.11
    assert c[("WC","Hard","R")]["hold_pct_gap_vs_propia_directa_pp"]==-2.92
    assert c[("Q","Grass","L")]["small_cell"] is True and c[("Q","Grass","L")]["player_matches"]==87
    assert D["own_contrasts"][0]["hold_gap_pp"]==-0.79
    assert D["correlations"][0]["r"]==0.862
    print("OK test_atp_style_own_entry_surface_own_hand")
if __name__=="__main__": main()
