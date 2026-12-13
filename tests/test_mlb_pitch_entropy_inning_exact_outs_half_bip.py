#!/usr/bin/env python3
"""Tests pieza 363: entropía entrada exacta x outs x mitad BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_inning_exact_outs_half.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123869 and m["cells_total"]==60
    assert m["small_cells"]==6 and m["absent_cells"]==[]
    ic={c["phase"]:c for c in D["inning_contrasts"]}
    assert ic["Entrada 9"]["gap_baja_alta_0outs"]==-0.145
    assert ic["Entrada 9"]["gap_baja_alta_1out"]==-0.207
    assert ic["Entrada 9"]["gap_baja_alta_2outs"]==-0.173
    assert ic["Entrada 8"]["gap_baja_alta_0outs"]==0.187
    assert D["contrasts"][1]["gap_1_3_0outs"]==-0.019
    assert D["contrasts"][1]["gap_7_9_2outs"]==0.06
    assert sum(c["bip"] for c in D["cells"])==123869
    assert D["correlations"][3]["r"]==0.062
    print("OK test_mlb_pitch_entropy_inning_exact_outs_half_bip")
if __name__=="__main__": main()
