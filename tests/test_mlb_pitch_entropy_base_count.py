#!/usr/bin/env python3
"""Tests pieza 267: entropía bases x conteo BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_base_count.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["bip"]==123869
    assert D["meta"]["absent_cells"]==[]
    assert D["meta"]["small_cells"]==54
    assert len(D["cells"])==96
    assert sum(x["bip"] for x in D["cells"])==123869
    p={(x["pool"],x["strike_group"]):x for x in D["pools"]}
    assert p[("vacias","s0")]["entropy_bits"]==2.551
    assert p[("risp","s0")]["entropy_bits"]==2.866
    assert p[("risp","s2")]["entropy_bits"]==2.909
    c=D["contrasts"][0]
    assert c["s0"]==0.315 and c["s2"]==0.03
    assert c["interaction_s2_menos_s0"]==-0.285
    assert D["contrasts"][2]["vacias"]==0.328 and D["contrasts"][2]["risp"]==0.043
    print("OK test_mlb_pitch_entropy_base_count")
if __name__=="__main__": main()
