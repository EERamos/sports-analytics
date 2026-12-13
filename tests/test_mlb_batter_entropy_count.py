#!/usr/bin/env python3
"""Tests pieza 199: entropía por conteo y bateador BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_batter_entropy_count.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123869 and m["batters_qualified"]==178 and m["batters_delta"]==178
    lg={x["bucket"]:x for x in D["league"]}
    assert lg["ahead"]["entropy_bits"]==2.597 and lg["ahead"]["xwoba"]==0.382
    assert lg["behind"]["entropy_bits"]==2.968 and lg["behind"]["xwoba"]==0.34
    assert sum(x["bip"] for x in D["league"])==123869
    assert D["batters"][0]["name"]=="Kyle Tucker" and D["batters"][0]["delta_ahead_behind"]==0.114
    assert D["batters"][-1]["name"]=="Sal Frelick" and D["batters"][-1]["delta_ahead_behind"]==-0.812
    corrs={x["key"]:x["r"] for x in D["correlations"]}
    assert corrs["entropy_ahead"]==0.461 and corrs["entropy_behind"]==-0.074
    print("OK test_mlb_batter_entropy_count")
if __name__=="__main__": main()
