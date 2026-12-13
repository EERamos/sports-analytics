#!/usr/bin/env python3
"""Tests pieza 371: entropía entrada exacta x conteo x mitad BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_inning_exact_count_half.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123869 and m["cells_total"]==60 and len(D["cells"])==60
    assert m["small_cells"]==24 and m["absent_cells"]==[]
    assert sum(c["bip"] for c in D["cells"])==123869
    assert D["contrasts"][0]["gap_1_3_alta"]==0.123 and D["contrasts"][0]["gap_1_3_baja"]==0.126
    assert D["contrasts"][0]["gap_7_9_baja"]==-0.017 and D["contrasts"][0]["interaction_baja_7_9"]==-0.03
    inn={c["phase"]:c for c in D["inning_contrasts"]}
    assert inn["Entrada 9"]["gap_baja_alta_bateador"]==-0.61
    assert inn["Entrada 9"]["gap_baja_alta_temprano"]==-0.191
    assert inn["Entrada 8"]["gap_baja_alta_bateador"]==0.262
    assert inn["Entrada 1"]["gap_dos_strikes_temprano_baja"]==0.205
    assert D["correlations"][3]["r"]==-0.607
    print("OK test_mlb_pitch_entropy_inning_exact_count_half_bip")
if __name__=="__main__": main()
