#!/usr/bin/env python3
"""Tests pieza 207: entropía por entrada BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_inning.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123869 and m["pitchers_qualified"]==135
    assert m["pitchers_delta"]==14
    assert sum(x["bip"] for x in D["by_inning"])==123869
    inn={x["bucket"]:x for x in D["by_inning"]}
    assert inn["1"]["entropy_bits"]==2.773 and inn["9"]["entropy_bits"]==2.867
    assert D["league"][0]["entropy_bits"]==2.824 and D["league"][2]["entropy_bits"]==2.846
    print("OK test_mlb_pitch_entropy_inning")
if __name__=="__main__": main()
