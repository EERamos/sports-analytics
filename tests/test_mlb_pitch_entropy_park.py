#!/usr/bin/env python3
"""Tests pieza 227: entropía por parque BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_park.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123869 and m["parks"]==30
    assert sum(x["bip"] for x in D["parks"])==123869
    assert D["league"]["entropy_bits"]==2.855
    assert D["parks"][0]["park"]=="TOR" and D["parks"][0]["entropy_bits"]==2.928
    assert D["parks"][-1]["park"]=="TB" and D["parks"][-1]["entropy_bits"]==2.764
    c={x["key"]:x for x in D["correlations"]}
    assert c["entropy_half1_vs_entropy_half2"]["r"]==0.279
    assert c["entropy_bits_vs_xwoba"]["r"]==0.097
    print("OK test_mlb_pitch_entropy_park")
if __name__=="__main__": main()
