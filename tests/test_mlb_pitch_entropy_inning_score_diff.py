#!/usr/bin/env python3
"""Tests pieza 255: entropía entrada x marcador BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_inning_score_diff.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["bip"]==123869 and D["meta"]["columns"]==119
    assert len(D["cells"])==28 and sum(x["bip"] for x in D["cells"])==123869
    c=D["contrasts"][1]
    assert c["entradas_1_3"]==0.001 and c["entradas_7_9"]==0.348
    assert c["interaction_tarde_menos_temprana"]==0.347
    assert D["contrasts"][2]["entradas_7_9"]==0.001
    print("OK test_mlb_pitch_entropy_inning_score_diff")
if __name__=="__main__": main()
