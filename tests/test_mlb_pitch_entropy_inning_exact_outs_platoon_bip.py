#!/usr/bin/env python3
"""Tests pieza 391: entropía entrada exacta x outs x platoon BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_inning_exact_outs_platoon.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123869 and m["cells_total"]==60 and m["small_cells"]==6
    assert m["absent_cells"]==[] and len(D["cells"])==60
    assert sum(x["bip"] for x in D["cells"])==123869
    con=D["contrasts"][0]
    assert con["gap_7_9_mismo"]==0.041 and con["gap_7_9_contrario"]==0.007
    assert con["gap_1_3_mismo"]==0.071 and con["interaction_contrario_7_9"]==-0.034
    assert D["contrasts"][1]["gap_7_9_0outs"]==0.096 and D["contrasts"][1]["gap_7_9_1out"]==0.127
    assert D["contrasts"][1]["gap_7_9_2outs"]==0.062
    assert D["correlations"][1]["r"]==0.664
    print("OK test_mlb_pitch_entropy_inning_exact_outs_platoon_bip")
if __name__=="__main__": main()
