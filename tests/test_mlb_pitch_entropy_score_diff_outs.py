#!/usr/bin/env python3
"""Tests pieza 251: entropía marcador x outs BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_score_diff_outs.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["bip"]==123869 and D["meta"]["columns"]==119
    assert D["meta"]["bat_score_diff_mismatch"]==0
    assert len(D["cells"])==21 and sum(x["bip"] for x in D["cells"])==123869
    c=D["contrasts"]
    assert c[1]["outs_0"]==0.247 and c[1]["outs_2"]==0.206
    assert c[1]["interaction_2outs_menos_0outs"]==-0.041
    assert c[2]["outs_0"]==-0.031 and c[0]["outs_0"]==0.125
    print("OK test_mlb_pitch_entropy_score_diff_outs")
if __name__=="__main__": main()
