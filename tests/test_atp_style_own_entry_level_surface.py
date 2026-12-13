#!/usr/bin/env python3
"""Tests pieza 365: huella entrada propia x nivel x superficie (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_own_entry_level_surface.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==25462 and m["tourney_date_max"]=="20260525"
    assert m["cells_total"]==36 and len(D["cells"])==32 and len(m["absent_cells"])==4
    assert all(a["level"]=="M" and a["surface"]=="Grass" for a in m["absent_cells"])
    assert m["small_cells"]==11 and m["excluded"]["nivel_D"]==2105 and m["excluded"]["nivel_F"]==223
    C={(c["own_entry"],c["level"],c["surface"]):c for c in D["cells"]}
    assert C[("Q","G","Hard")]["hold_pct_gap_vs_propia_directa_pp"]==-4.63
    assert C[("Q","A","Hard")]["hold_pct_gap_vs_propia_directa_pp"]==-3.2
    assert C[("Q","G","Clay")]["hold_pct_gap_vs_propia_directa_pp"]==-6.48
    assert C[("WC","A","Hard")]["hold_pct_gap_vs_propia_directa_pp"]==-4.14
    assert C[("WC","M","Hard")]["hold_pct_gap_vs_propia_directa_pp"]==-2.52
    assert C[("WC","G","Grass")]["small_cell"] is True
    assert D["correlations"][0]["r"]==0.878
    print("OK test_atp_style_own_entry_level_surface")
if __name__=="__main__": main()
