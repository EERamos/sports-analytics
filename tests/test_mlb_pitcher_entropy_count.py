#!/usr/bin/env python3
"""Tests pieza 203: entropía lanzador por conteo BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitcher_entropy_count.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123869 and m["pitchers_qualified"]==135 and m["pitchers_delta"]==135
    league={x["bucket"]:x for x in D["league"]}
    assert league["pitcher_ahead"]["entropy_bits"]==2.968 and league["batter_ahead"]["entropy_bits"]==2.597
    assert D["by_delta"][-1]["pitchers"]==101
    assert D["pitchers"][0]["delta_pitcher_batter_ahead"]==0.854
    corr={x["key"]:x for x in D["correlations"]}
    assert corr["persist"]["r"]==0.725 and corr["delta"]["r"]==0.067
    print("OK test_mlb_pitcher_entropy_count")
if __name__=="__main__": main()
