#!/usr/bin/env python3
"""Tests pieza 331: entropía entrada exacta x marcador BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_inning_exact_score.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123869 and m["small_cells"]==9
    assert sum(c["bip"] for c in D["cells"])==123869 and len(D["cells"])==50
    C={(c["phase"],c["pool"]):c for c in D["cells"]}
    assert C[("Entrada 9","ganando5")]["entropy_bits"]==3.178
    assert C[("Entrada 9","ganando5")]["mix"]["EP"]==0.1364
    assert C[("Entrada 1","ganando5")]["small_cell"]
    g={c["phase"]:c for c in D["inning_contrasts"]}
    assert g["Entrada 1"]["entropy_ganando5_menos_cerrado"]==-0.005
    assert g["Entrada 8"]["entropy_ganando5_menos_cerrado"]==0.433
    assert g["Entrada 9"]["entropy_ganando5_menos_cerrado"]==0.43
    assert D["contrasts"][0]["gap_ganando5_cerrado_slope"]==0.0556
    assert D["contrasts"][1]["gap_7_9"]==0.348 and D["contrasts"][1]["gap_10p"]==-0.591
    print("OK test_mlb_pitch_entropy_inning_exact_score")
if __name__=="__main__": main()
