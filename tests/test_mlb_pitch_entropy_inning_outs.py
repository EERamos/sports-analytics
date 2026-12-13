#!/usr/bin/env python3
"""Tests pieza 319: entropía entrada x outs BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_inning_outs.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123869 and m["small_cells"]==1 and m["absent_cells"]==[]
    assert sum(c["bip"] for c in D["cells"])==123869 and len(D["cells"])==12
    p={c["phase"]:c for c in D["phase_contrasts"]}
    assert p["Entradas 1–3"]["entropy_outs2_menos_outs0"]==0.059
    assert p["Entradas 4–6"]["entropy_outs2_menos_outs0"]==0.0
    assert p["Entradas 7–9"]["entropy_outs2_menos_outs0"]==0.013
    assert p["Extras 10+"]["entropy_outs2_menos_outs0"]==-0.075
    assert p["Entradas 1–3"]["entropy_outs1_menos_outs0"]==0.079
    assert D["contrasts"][0]["interaction_outs2_menos_outs0"]==-0.02
    assert D["contrasts"][1]["outs2_primera_mitad"]==0.029
    small=[c for c in D["cells"] if c["small_cell"]]
    assert len(small)==1 and small[0]["bip"]==430
    print("OK test_mlb_pitch_entropy_inning_outs")
if __name__=="__main__": main()
