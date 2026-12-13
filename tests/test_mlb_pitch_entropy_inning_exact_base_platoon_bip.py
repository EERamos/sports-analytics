#!/usr/bin/env python3
"""Tests pieza 383: entropía entrada exacta x bases x platoon BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_inning_exact_base_platoon.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123869 and m["cells_total"]==60 and m["small_cells"]==4
    assert m["absent_cells"]==[] and len(D["cells"])==60
    assert sum(x["bip"] for x in D["cells"])==123869
    con=D["contrasts"][0]
    assert con["gap_7_9_mismo"]==0.053 and con["gap_7_9_contrario"]==0.093
    assert con["gap_4_6_mismo"]==-0.009 and con["interaction_contrario_7_9"]==0.04
    assert D["contrasts"][1]["gap_7_9_vacias"]==0.08 and D["contrasts"][1]["gap_7_9_risp"]==0.12
    assert D["contrasts"][1]["gap_1_3_solo_1a"]==0.148
    assert D["correlations"][3]["r"]==0.401
    print("OK test_mlb_pitch_entropy_inning_exact_base_platoon_bip")
if __name__=="__main__": main()
