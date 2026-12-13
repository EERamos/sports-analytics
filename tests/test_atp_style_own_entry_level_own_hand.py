#!/usr/bin/env python3
"""Tests pieza 369: huella entrada propia x nivel x mano propia (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_own_entry_level_own_hand.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==25462 and m["tourney_date_max"]=="20260525"
    assert m["cells_total"]==24 and len(D["cells"])==24 and m["absent_cells"]==[]
    assert m["small_cells"]==8 and m["excluded"]["mano_propia_desconocida"]==67
    C={(c["own_entry"],c["level"],c["own_hand"]):c for c in D["cells"]}
    assert C[("Q","G","R")]["hold_pct_gap_vs_propia_directa_pp"]==-5.24
    assert C[("Q","G","L")]["hold_pct_gap_vs_propia_directa_pp"]==-2.26
    assert C[("Q","G","L")]["small_cell"] is True and C[("Q","A","L")]["player_matches"]==565
    assert C[("WC","G","R")]["hold_pct_gap_vs_propia_directa_pp"]==-3.63
    assert C[("WC","M","R")]["hold_pct_gap_vs_propia_directa_pp"]==-3.66
    assert C[("WC","A","R")]["hold_pct_gap_vs_propia_directa_pp"]==-3.64
    assert C[("WC","G","L")]["player_matches"]==43 and C[("WC","G","L")]["small_cell"] is True
    q=[c for c in D["contrasts"] if c["own_entry"]=="Q"]
    assert [c["interaccion_zurdo_menos_diestro_pp"] for c in q]==[2.98,1.98,1.31]
    assert D["correlations"][0]["r"]==0.746
    print("OK test_atp_style_own_entry_level_own_hand")
if __name__=="__main__": main()
