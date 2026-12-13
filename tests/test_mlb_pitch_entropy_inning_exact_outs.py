#!/usr/bin/env python3
"""Tests pieza 327: entropía entrada exacta x outs BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_inning_exact_outs.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123869 and m["small_cells"]==1
    assert sum(c["bip"] for c in D["cells"])==123869 and len(D["cells"])==30
    C={(c["phase"],c["pool"]):c for c in D["cells"]}
    assert C[("Entrada 1","outs0")]["entropy_bits"]==2.666
    assert C[("Entrada 1","outs2")]["entropy_bits"]==2.809
    assert C[("Extras 10+","outs2")]["small_cell"]
    g={c["phase"]:c for c in D["inning_contrasts"]}
    assert g["Entrada 1"]["entropy_outs2_menos_outs0"]==0.143
    assert g["Entrada 4"]["entropy_outs2_menos_outs0"]==-0.008
    assert g["Entrada 9"]["entropy_outs2_menos_outs0"]==-0.006
    assert D["contrasts"][0]["gap_outs2_outs0_slope"]==-0.0106
    assert D["contrasts"][1]["gap_1_3"]==0.059 and D["contrasts"][1]["gap_10p"]==-0.075
    print("OK test_mlb_pitch_entropy_inning_exact_outs")
if __name__=="__main__": main()
