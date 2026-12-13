#!/usr/bin/env python3
"""Tests pieza 395: entropía entrada exacta x mitad x platoon BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_inning_exact_half_platoon.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123869 and m["cells_total"]==40 and m["small_cells"]==4
    assert m["absent_cells"]==[] and len(D["cells"])==40
    assert sum(x["bip"] for x in D["cells"])==123869
    con=D["contrasts"][0]
    assert con["gap_7_9_mismo"]==0.036 and con["gap_7_9_contrario"]==0.027
    assert con["gap_1_3_contrario"]==-0.03 and con["interaction_contrario_7_9"]==-0.009
    assert D["contrasts"][1]["gap_7_9_alta"]==0.099 and D["contrasts"][1]["gap_7_9_baja"]==0.09
    assert D["inning_contrasts"][8]["gap_baja_alta_contrario"]==-0.216
    assert D["correlations"][1]["r"]==0.623
    print("OK test_mlb_pitch_entropy_inning_exact_half_platoon_bip")
if __name__=="__main__": main()
