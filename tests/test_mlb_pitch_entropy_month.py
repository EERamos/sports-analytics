#!/usr/bin/env python3
"""Tests pieza 239: entropía por mes BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_month.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["bip"]==123869
    assert sum(x["bip"] for x in D["by_month"])==123869
    m={x["month"]:x for x in D["by_month"]}
    assert m[4]["entropy_bits"]==2.874 and m[9]["entropy_bits"]==2.818
    assert D["teams"][0]["team"]=="ATL" and D["teams"][0]["entropy_gap_bits"]==0.234
    assert D["correlations"][0]["r"]==0.594
    print("OK test_mlb_pitch_entropy_month")
if __name__=="__main__": main()
