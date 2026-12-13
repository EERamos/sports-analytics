#!/usr/bin/env python3
"""Tests pieza 219: entropía por diferencia de marcador BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_score_diff.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123869 and m["columns"]==119
    assert m["diff_rows_checked"]==123869 and m["pitchers_delta"]==35
    assert sum(x["bip"] for x in D["league"])==123869
    rows={x["bucket"]:x for x in D["league"]}
    assert rows["ge_5"]["entropy_bits"]==3.041 and rows["le_-5"]["entropy_bits"]==2.791
    assert rows["ge_5"]["mix"]["EP"]==0.04 and rows["le_-5"]["mix"]["EP"]==0.0024
    c={x["key"]:x for x in D["correlations"]}
    assert c["persist"]["r"]==0.942
    q=[p for p in D["pitchers"] if p["delta_blow_minus_close"] is not None]
    assert q[0]["name"]=="Bryan Woo" and len(q)==35
    print("OK test_mlb_pitch_entropy_score_diff")
if __name__=="__main__": main()
