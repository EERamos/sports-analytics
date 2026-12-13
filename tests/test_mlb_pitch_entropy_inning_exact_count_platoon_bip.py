#!/usr/bin/env python3
"""Tests pieza 387: entropía entrada exacta x conteo x platoon BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_inning_exact_count_platoon.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123869 and m["cells_total"]==60 and m["small_cells"]==19
    assert m["absent_cells"]==[] and len(D["cells"])==60
    assert sum(x["bip"] for x in D["cells"])==123869
    con=D["contrasts"][0]
    assert con["gap_7_9_mismo"]==0.115 and con["gap_7_9_contrario"]==-0.051
    assert con["gap_1_3_mismo"]==0.309 and con["interaction_contrario_7_9"]==-0.166
    assert D["contrasts"][1]["gap_7_9_temprano"]==0.186 and D["contrasts"][1]["gap_7_9_dos_strikes"]==0.02
    assert D["contrasts"][1]["gap_1_3_dos_strikes"]==-0.042
    assert D["correlations"][3]["r"]==-0.58
    print("OK test_mlb_pitch_entropy_inning_exact_count_platoon_bip")
if __name__=="__main__": main()
