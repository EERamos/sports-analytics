#!/usr/bin/env python3
"""Tests pieza 187: mezcla por conteo exacto BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_mix_count.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123869 and m["columns"]==119
    assert len(D["by_count"])==12 and sum(x["n"] for x in D["by_count"])==123869
    c={x["count"]:x for x in D["by_count"]}
    assert c["3-0"]["share_FF"]==0.6082 and c["3-0"]["entropy_bits"]==1.574
    assert max(D["by_count"],key=lambda x:x["entropy_bits"])["count"]=="0-1"
    si=[x for x in D["mix"] if x["type"]=="SI"][0]
    assert si["gap_0_2_pp"]==-17.42
    print("OK test_mlb_pitch_mix_count")
if __name__=="__main__": main()
