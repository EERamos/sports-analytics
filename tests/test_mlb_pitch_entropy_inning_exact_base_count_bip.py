#!/usr/bin/env python3
"""Tests pieza 359: entropía entrada exacta x bases x conteo BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_inning_exact_base_count.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123869 and m["cells_total"]==90 and m["small_cells"]==34
    assert m["absent_cells"]==[]
    assert sum(c["bip"] for c in D["cells"])==123869
    gap=D["contrasts"][0]
    assert gap["gap_7_9_vacias"]==0.015 and gap["gap_7_9_risp"]==-0.08
    assert gap["interaction_risp_7_9"]==-0.095 and gap["interaction_risp_1_3"]==-0.106
    assert D["contrasts"][1]["gap_7_9_bateador"]==0.572
    assert D["contrasts"][1]["gap_1_3_bateador"]==0.588
    assert D["contrasts"][1]["gap_7_9_dos_strikes"]==0.008
    assert D["correlations"][3]["r"]==-0.609
    print("OK test_mlb_pitch_entropy_inning_exact_base_count_bip")
if __name__=="__main__": main()
