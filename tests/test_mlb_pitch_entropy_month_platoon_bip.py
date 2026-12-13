#!/usr/bin/env python3
"""Tests pieza 403: entropía mes x platoon BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_month_platoon.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123869 and m["small_cells"]==0 and m["state_small_cells"]==1
    assert m["absent_cells"]==[] and m["state_absent_cells"]==[]
    assert len(D["cells"])==14 and sum(c["bip"] for c in D["cells"])==123869
    pools={(c["pool_days"],c["pool"]):c for c in D["pools"]}
    assert pools[("primera_mitad","contrario")]["entropy_bits"]==2.811
    assert pools[("primera_mitad","mismo")]["entropy_bits"]==2.724
    assert pools[("segunda_mitad","contrario")]["entropy_bits"]==2.805
    assert pools[("segunda_mitad","mismo")]["entropy_bits"]==2.727
    assert D["contrasts"][0]["interaction_contrario_menos_mismo"]==-0.009
    assert D["contrasts"][1]["contrario_menos_mismo_primera_mitad"]==0.087
    assert D["contrasts"][1]["contrario_menos_mismo_segunda_mitad"]==0.078
    mc={c["month"]:c for c in D["month_contrasts"]}
    assert mc["Marzo"]["entropy_contrario_menos_mismo"]==0.022
    assert mc["Septiembre"]["entropy_contrario_menos_mismo"]==0.112
    assert all(c["entropy_contrario_menos_mismo"]>0 for c in D["month_contrasts"])
    assert D["correlations"][0]["r"]==0.883
    print("OK test_mlb_pitch_entropy_month_platoon_bip")
if __name__=="__main__": main()
