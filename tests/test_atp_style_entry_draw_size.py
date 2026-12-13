#!/usr/bin/env python3
"""Tests pieza 249: huella entrada x cuadro (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_entry_draw_size.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["matches"]==27055 and D["meta"]["tourney_date_max"]=="20260525"
    assert len(D["cells"])==13 and len(D["meta"]["absent_cells"])==3
    c={x["entry"]:x for x in D["contrasts"]}
    assert c["Q"]["hold_gap_24_32_pp"]==-3.26 and c["Q"]["hold_gap_96_128_pp"]==-4.13
    assert c["Q"]["hold_interaction_grande_menos_chico_pp"]==-0.87
    assert c["WC"]["hold_interaction_grande_menos_chico_pp"]==0.05
    assert c["LL"]["hold_gap_48_64_pp"]==-6.51
    print("OK test_atp_style_entry_draw_size")
if __name__=="__main__": main()
