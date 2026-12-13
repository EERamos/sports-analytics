#!/usr/bin/env python3
"""Tests pieza 357: huella entrada x superficie x altura propia (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_own_entry_surface_own_height.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==26675 and m["tourney_date_max"]=="20260525"
    assert m["cells_total"]==36 and m["small_cells"]==13 and m["absent_cells"]==[]
    assert m["excluded"]["sin_altura_propia"]==473
    c={(x["own_entry"],x["own_height"]):x for x in D["contrasts"]}
    assert c[("Q","<186")]["hold_gap_Hard_pp"]==-2.16 and c[("Q","191+")]["hold_gap_Hard_pp"]==-4.14
    assert c[("WC","<186")]["hold_gap_Hard_pp"]==-2.87 and c[("WC","191+")]["hold_gap_Hard_pp"]==-2.67
    o={(x["own_entry"],x["surface"]):x for x in D["own_contrasts"]}
    assert o[("directa","Hard")]["hold_gap_pp"]==-5.93 and o[("directa","Hard")]["return_gap_pp"]==1.39
    assert o[("directa","Grass")]["hold_gap_pp"]==-6.17
    assert D["correlations"][0]["r"]==0.871
    print("OK test_atp_style_own_entry_surface_own_height")
if __name__=="__main__": main()
