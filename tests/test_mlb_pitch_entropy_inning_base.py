#!/usr/bin/env python3
"""Tests pieza 271: entropía entrada x bases BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_inning_base.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["bip"]==123869
    assert D["meta"]["absent_cells"]==[] and D["meta"]["small_cells"]==7
    assert len(D["cells"])==32
    assert sum(x["bip"] for x in D["cells"])==123869
    c=D["contrasts"][0]
    assert c["p1_3"]==0.151 and c["p7_9"]==0.082 and c["p10p"]==0.301
    assert c["interaction_7_9_menos_1_3"]==-0.069
    p={(x["pool"],x["phase"]):x for x in D["pools"]}
    assert p[("vacias","10p")]["bip"]==80
    assert p[("risp","1_3")]["entropy_bits"]==2.923
    print("OK test_mlb_pitch_entropy_inning_base")
if __name__=="__main__": main()
