#!/usr/bin/env python3
"""Tests pieza 281: huella entrada x edad del rival (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_entry_opponent_age.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["matches"]==27055 and D["meta"]["small_cells"]==2
    assert D["meta"]["excluded"]["sin_edad_rival"]==2
    assert len(D["cells"])==20 and D["meta"]["absent_cells"]==[]
    c={x["entry"]:x for x in D["contrasts"]}
    assert c["Q"]["hold_gap_33p_pp"]==-4.12 and c["Q"]["hold_interaction_33p_menos_lt21_pp"]==-0.31
    assert c["WC"]["hold_gap_33p_pp"]==-4.27 and c["LL"]["hold_gap_lt21_pp"]==-5.83
    assert c["LL"]["n_lt21"]==88 and c["LL"]["n_33p"]==159
    assert D["opponent_contrast"]["hold_directa_veterano_menos_joven_pp"]==0.66
    print("OK test_atp_style_entry_opponent_age")
if __name__=="__main__": main()
