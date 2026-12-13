#!/usr/bin/env python3
"""Tests pieza 379: entropía entrada exacta x marcador x platoon BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_inning_exact_score_platoon.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123869 and m["cells_total"]==100 and m["small_cells"]==28
    assert m["absent_cells"]==[] and len(D["cells"])==100
    assert sum(x["bip"] for x in D["cells"])==123869
    con=D["contrasts"][0]
    assert con["gap_7_9_mismo"]==0.401 and con["gap_7_9_contrario"]==0.318
    assert con["gap_1_3_mismo"]==0.045 and con["interaction_contrario_7_9"]==-0.083
    assert D["contrasts"][1]["gap_7_9_cerrado"]==0.102 and D["contrasts"][1]["gap_7_9_ganando5"]==0.019
    ic={x["phase"]:x for x in D["inning_contrasts"]}
    assert ic["Entrada 8"]["gap_ganando5_cerrado_mismo"]==0.521
    assert ic["Entrada 9"]["gap_ganando5_cerrado_contrario"]==0.441
    assert D["correlations"][3]["r"]==-0.426
    print("OK test_mlb_pitch_entropy_inning_exact_score_platoon_bip")
if __name__=="__main__": main()
