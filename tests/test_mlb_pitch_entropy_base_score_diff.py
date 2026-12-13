#!/usr/bin/env python3
"""Tests pieza 259: entropía bases x marcador BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_base_score_diff.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["bip"]==123869 and D["meta"]["columns"]==119
    assert len(D["cells"])==56 and sum(x["bip"] for x in D["cells"])==123869
    c=D["contrasts"][0]
    assert c["cerrado"]==0.098 and c["paliza_favor"]==0.108 and c["paliza_contra"]==0.107
    assert c["interaction_favor_menos_cerrado"]==0.01
    assert "251" in D["meta"]["pivot_note"]
    print("OK test_mlb_pitch_entropy_base_score_diff")
if __name__=="__main__": main()
