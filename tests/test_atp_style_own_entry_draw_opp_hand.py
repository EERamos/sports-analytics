#!/usr/bin/env python3
"""Tests pieza 401: huella entrada x cuadro x mano del rival (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_own_entry_draw_opp_hand.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==25392 and m["cells_total"]==24 and m["small_cells"]==7
    assert m["absent_cells"]==[]
    assert m["opp_hand_axis_counts"]=={"R":43050,"L":6963}
    C={(c["own_entry"],c["draw_cohort"],c["opp_hand"]):c for c in D["cells"]}
    assert len(C)==24
    assert C[("directa","le32","L")]["hold_pct"]==0.8045
    assert C[("directa","le32","R")]["player_matches"]==17192
    assert C[("Q","96_128","L")]["hold_pct_gap_vs_propia_directa_pp"]==-4.8
    assert C[("Q","96_128","R")]["hold_pct_gap_vs_propia_directa_pp"]==-4.0
    assert C[("WC","le32","L")]["hold_pct_gap_vs_propia_directa_pp"]==-5.7
    assert C[("LL","96_128","L")]["small_cell"] is True
    H={(c["own_entry"],c["draw_cohort"]):c for c in D["opp_hand_contrasts"]}
    assert H[("directa","le32")]["hold_gap_pp"]==-0.11
    assert H[("directa","96_128")]["hold_gap_pp"]==0.45
    assert D["correlations"][0]["r"]==0.805
    print("OK test_atp_style_own_entry_draw_opp_hand")
if __name__=="__main__": main()
