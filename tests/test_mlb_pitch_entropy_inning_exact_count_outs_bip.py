#!/usr/bin/env python3
"""Tests pieza 351: entropía entrada exacta x conteo x outs BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_inning_exact_count_outs.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123869 and m["cells_total"]==90 and m["small_cells"]==36
    assert m["absent_cells"]==[]
    assert sum(c["bip"] for c in D["cells"])==123869
    gap=D["contrasts"][0]
    assert gap["gap_1_3_0"]==0.178 and gap["gap_1_3_2"]==0.093 and gap["interaction_1_3"]==-0.085
    assert gap["gap_7_9_2"]==-0.039 and gap["interaction_7_9"]==-0.09
    assert D["contrasts"][1]["gap_4_6_bateador"]==0.317
    assert D["contrasts"][2]["slope_dos_strikes"]==-0.0102
    assert D["correlations"][3]["r"]==-0.737
    print("OK test_mlb_pitch_entropy_inning_exact_count_outs_bip")
if __name__=="__main__": main()
