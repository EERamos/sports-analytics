#!/usr/bin/env python3
"""Tests pieza 397: huella entrada x cuadro x mano propia (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_own_entry_draw_own_hand.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==25392 and m["cells_total"]==24 and m["small_cells"]==7
    assert m["absent_cells"]==[] and m["tourney_date_max"]=="20260525"
    assert m["own_hand_axis_counts"]=={"R":43028,"L":6985}
    assert len(D["cells"])==24
    c={(x["own_entry"],x["own_hand"]):x for x in D["contrasts"]}
    assert c[("Q","R")]["hold_gap_le32_pp"]==-3.46 and c[("Q","R")]["hold_gap_96_128_pp"]==-4.56
    assert c[("Q","R")]["interaccion_grande_menos_chico_pp"]==-1.1
    assert c[("Q","L")]["hold_gap_le32_pp"]==-2.16 and c[("Q","L")]["hold_gap_96_128_pp"]==-1.32
    assert c[("WC","L")]["hold_gap_96_128_pp"]==-6.9 and c[("WC","L")]["small_96_128"] is True
    assert D["correlations"][0]["r"]==0.714
    print("OK test_atp_style_own_entry_draw_own_hand")
if __name__=="__main__": main()
