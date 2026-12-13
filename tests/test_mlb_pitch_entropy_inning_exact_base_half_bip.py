#!/usr/bin/env python3
"""Tests pieza 367: entropía entrada exacta x bases x mitad BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_inning_exact_base_half.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123869 and m["cells_total"]==60 and len(D["cells"])==60
    assert m["small_cells"]==4 and m["absent_cells"]==[]
    assert sum(c["bip"] for c in D["cells"])==123869
    pools={(c["pool_phases"],c["bases"],c["half"]):c for c in D["pools"]}
    assert pools[("1_3","risp","alta")]["entropy_bits"]==2.941
    assert D["contrasts"][0]["gap_1_3_alta"]==0.165 and D["contrasts"][0]["gap_1_3_baja"]==0.135
    assert D["contrasts"][0]["interaction_baja_7_9"]==0.005
    inn={c["phase"]:c for c in D["inning_contrasts"]}
    assert inn["Entrada 9"]["gap_baja_alta_vacias"]==-0.177
    assert inn["Entrada 9"]["gap_baja_alta_risp"]==-0.162
    assert inn["Entrada 8"]["gap_baja_alta_risp"]==0.162
    assert D["correlations"][3]["r"]==-0.053
    print("OK test_mlb_pitch_entropy_inning_exact_base_half_bip")
if __name__=="__main__": main()
