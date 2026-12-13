#!/usr/bin/env python3
"""Tests pieza 247: entropía bases x outs BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_base_outs.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["bip"]==123869 and D["meta"]["columns"]==119
    assert len(D["cells"])==24 and sum(x["bip"] for x in D["cells"])==123869
    c=D["contrasts"]
    assert c[0]["outs_0"]==0.136 and c[0]["outs_2"]==0.074
    assert c[0]["interaction_2outs_menos_0outs"]==-0.062
    assert c[1]["outs_0"]==0.177 and c[1]["outs_2"]==-0.019
    assert c[1]["interaction_2outs_menos_0outs"]==-0.196
    print("OK test_mlb_pitch_entropy_base_outs")
if __name__=="__main__": main()
