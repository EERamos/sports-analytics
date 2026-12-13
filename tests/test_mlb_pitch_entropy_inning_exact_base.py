#!/usr/bin/env python3
"""Tests pieza 323: entropía entrada exacta x bases BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_inning_exact_base.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123869 and m["small_cells"]==2 and m["absent_cells"]==[]
    assert sum(c["bip"] for c in D["cells"])==123869 and len(D["cells"])==30
    p={c["phase"]:c for c in D["inning_contrasts"]}
    assert p["Entrada 1"]["entropy_risp_menos_vacias"]==0.192
    assert p["Entrada 4"]["entropy_risp_menos_vacias"]==0.03
    assert p["Entrada 7"]["entropy_risp_menos_vacias"]==0.022
    assert p["Entrada 9"]["entropy_risp_menos_vacias"]==0.102
    assert p["Extras 10+"]["entropy_risp_menos_vacias"]==0.301
    assert D["contrasts"][0]["gap_risp_vacias_slope"]==-0.0115
    assert D["contrasts"][0]["vacias"]==0.0077 and D["contrasts"][0]["risp"]==-0.0039
    assert D["contrasts"][1]["gap_1_3"]==0.151 and D["contrasts"][1]["interaction_7_9_menos_1_3"]==-0.069
    small=[c for c in D["cells"] if c["small_cell"]]
    assert sorted(c["bip"] for c in small)==[80,121]
    print("OK test_mlb_pitch_entropy_inning_exact_base")
if __name__=="__main__": main()
