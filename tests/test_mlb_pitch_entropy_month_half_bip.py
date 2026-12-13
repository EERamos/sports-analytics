#!/usr/bin/env python3
"""Tests pieza 407: entropía mes x mitad de entrada BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_month_half.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123869 and m["small_cells"]==0 and m["state_small_cells"]==0
    assert m["absent_cells"]==[] and m["state_absent_cells"]==[]
    assert len(D["cells"])==14 and sum(c["bip"] for c in D["cells"])==123869
    pools={(c["pool_days"],c["pool"]):c for c in D["pools"]}
    assert pools[("primera_mitad","alta")]["entropy_bits"]==2.864
    assert pools[("primera_mitad","baja")]["entropy_bits"]==2.855
    assert pools[("segunda_mitad","alta")]["entropy_bits"]==2.838
    assert pools[("segunda_mitad","baja")]["entropy_bits"]==2.862
    assert D["contrasts"][0]["interaction_baja_menos_alta"]==0.033
    assert D["contrasts"][1]["baja_menos_alta_primera_mitad"]==-0.009
    assert D["contrasts"][1]["baja_menos_alta_segunda_mitad"]==0.024
    mc={c["month"]:c for c in D["month_contrasts"]}
    assert mc["Julio"]["entropy_baja_menos_alta"]==0.064
    assert mc["Junio"]["entropy_baja_menos_alta"]==-0.021
    assert D["correlations"][0]["r"]==0.1
    print("OK test_mlb_pitch_entropy_month_half_bip")
if __name__=="__main__": main()
