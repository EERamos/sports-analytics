#!/usr/bin/env python3
"""Tests pieza 215: entropía por outs BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_outs.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123869 and m["columns"]==119
    assert m["outs_field"]==["outs_when_up"]
    assert sum(x["bip"] for x in D["league"])==123869
    assert sum(x["bip"] for x in D["by_cross"])==123869
    lg={x["bucket"]:x for x in D["league"]}
    assert lg[0]["entropy_bits"]==2.834 and lg[1]["entropy_bits"]==2.873
    assert lg[2]["entropy_bits"]==2.857
    assert m["pitchers_qualified"]==135 and m["pitchers_delta"]==135
    assert D["pitchers"][0]["name"]=="Chris Bassitt"
    print("OK test_mlb_pitch_entropy_outs")
if __name__=="__main__": main()
