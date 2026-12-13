#!/usr/bin/env python3
"""Tests pieza 223: entropía por leverage proxy BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_leverage.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123869 and m["rows_checked"]==123869
    assert m["pitchers_delta"]==5 and "NO es Leverage Index" in m["leverage_proxy"]
    rows={x["bucket"]:x for x in D["league"]}
    assert sum(x["bip"] for x in D["league"])==123869
    assert rows["alta"]["entropy_bits"]==2.786 and rows["media"]["entropy_bits"]==2.897
    assert rows["baja"]["entropy_bits"]==2.845
    score={x["bucket"]:x for x in D["by_score"]}
    assert score["5"]["entropy_bits"]==2.784 and score["2"]["entropy_bits"]==2.897
    assert "EP" not in rows["alta"]["mix"] and rows["media"]["mix"]["EP"]==0.0058
    print("OK test_mlb_pitch_entropy_leverage")
if __name__=="__main__": main()
