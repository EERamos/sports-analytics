#!/usr/bin/env python3
"""Tests pieza 195: entropía por bateador BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_batter_entropy_bip.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123869 and m["batters_qualified"]==178
    assert m["entropy_min"]==2.478 and m["entropy_max"]==3.114
    assert sum(x["batters"] for x in D["by_entropy"])==178
    assert D["by_entropy"][-1]["xwoba"]==0.387 and D["by_entropy"][0]["xwoba"]==0.339
    corr={x["key"]:x["r"] for x in D["correlations"]}
    assert corr["xwoba"]==0.248 and corr["split_half"]==0.557
    assert D["batters"][0]["name"]=="Bryce Harper" and D["batters"][0]["entropy_bip"]==3.114
    assert D["batters"][-1]["name"]=="Isaac Collins"
    print("OK test_mlb_batter_entropy_bip")
if __name__=="__main__": main()
