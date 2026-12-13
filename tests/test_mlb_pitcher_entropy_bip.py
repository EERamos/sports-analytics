#!/usr/bin/env python3
"""Tests pieza 191: entropía por lanzador BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitcher_entropy_bip.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123869 and m["pitchers_qualified"]==135
    assert m["mean_gap_usage"]==-0.019
    assert sum(x["pitchers"] for x in D["by_entropy"])==135
    c={x["key"]:x for x in D["correlations"]}
    assert c["usage_vs_bip"]["r"]==0.968 and c["split_half"]["r"]==0.956 and c["xwoba"]["r"]==0.127
    assert D["pitchers"][0]["name"]=="Seth Lugo" and D["pitchers"][0]["entropy_bip"]==2.885
    assert D["pitchers"][-1]["name"]=="Chase Burns"
    print("OK test_mlb_pitcher_entropy_bip")
if __name__=="__main__": main()
