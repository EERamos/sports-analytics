#!/usr/bin/env python3
"""Tests pieza 405: huella entrada x cuadro x altura propia (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_own_entry_draw_own_height.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==25359 and m["cells_total"]==36 and m["small_cells"]==14
    assert m["absent_cells"]==[]
    assert m["excluded"]["sin_altura_propia"]==109
    C={(c["own_entry"],c["draw_cohort"],c["own_height"]):c for c in D["cells"]}
    assert len(C)==36
    assert C[("directa","le32","191+")]["hold_pct"]==0.8407
    assert C[("directa","le32","<186")]["player_matches"]==9915
    assert C[("Q","96_128","191+")]["hold_pct_gap_vs_propia_directa_pp"]==-4.65
    assert C[("Q","le32","191+")]["hold_pct_gap_vs_propia_directa_pp"]==-4.02
    assert C[("LL","48_64","191+")]["small_cell"] is True
    H={(c["own_entry"],c["draw_cohort"]):c for c in D["own_height_contrasts"]}
    assert H[("directa","le32")]["hold_gap_pp"]==6.08
    assert H[("directa","96_128")]["hold_gap_pp"]==6.22
    assert D["correlations"][0]["r"]==0.875
    print("OK test_atp_style_own_entry_draw_own_height")
if __name__=="__main__": main()
