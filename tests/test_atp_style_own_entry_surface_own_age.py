#!/usr/bin/env python3
"""Tests pieza 361: huella entrada x superficie x edad propia (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_own_entry_surface_own_age.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==27036 and m["tourney_date_max"]=="20260525"
    assert m["small_cells"]==12 and m["cells_total"]==36 and m["absent_cells"]==[]
    assert m["excluded"]["sin_edad_propia"]==11
    C={(c["own_entry"],c["surface"],c["own_age"]):c for c in D["cells"]}
    assert C[("WC","Hard","<25")]["hold_pct_gap_vs_propia_directa_pp"]==-5.1
    assert C[("WC","Hard","25-29")]["hold_pct_gap_vs_propia_directa_pp"]==-1.28
    assert C[("Q","Hard","30+")]["hold_pct_gap_vs_propia_directa_pp"]==-4.18
    assert C[("directa","Hard","<25")]["hold_pct"]==0.8119
    assert C[("directa","Hard","30+")]["hold_pct"]==0.8068
    oc=[c for c in D["own_contrasts"] if c["own_entry"]=="directa" and c["surface"]=="Hard"][0]
    assert oc["hold_gap_pp"]==0.51
    assert D["correlations"][0]["r"]==0.895
    print("OK test_atp_style_own_entry_surface_own_age")
if __name__=="__main__": main()
