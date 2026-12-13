#!/usr/bin/env python3
"""Tests pieza 231: entropía local vs visitante BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_home_away.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123869 and m["teams_qualified"]==30
    assert sum(x["bip"] for x in D["by_side"])==123869
    side={x["side"]:x for x in D["by_side"]}
    assert side["local"]["entropy_bits"]==2.852 and side["visitante"]["entropy_bits"]==2.859
    assert D["teams"][0]["team"]=="AZ" and D["teams"][0]["entropy_gap_bits"]==0.102
    assert sum(1 for t in D["teams"] if t["entropy_gap_bits"]>0)==10
    c={x["key"]:x for x in D["correlations"]}
    assert c["entropy_home_vs_entropy_away"]["r"]==0.863
    print("OK test_mlb_pitch_entropy_home_away")
if __name__=="__main__": main()
