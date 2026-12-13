#!/usr/bin/env python3
"""Tests pieza 188: pase por bandas de longitud (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_length.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["total_passes"]==68515 and m["long_30"]==12774 and m["short_lt10"]==12598
    assert sum(x["n"] for x in D["by_length"])==68515
    a={x["group"]:x for x in D["by_length"]}
    assert a["30+ m"]["complete_pct"]==0.6221 and a["30+ m"]["xt_per_attempt"]==0.0047
    assert a["30+ m"]["xt_per_attempt"]==max(x["xt_per_attempt"] for x in D["by_length"])
    assert a["0–5 m"]["complete_pct"]==0.3991
    assert D["teams"][0]["team"]=="Iran" and D["teams"][0]["long_share"]==0.2702
    assert D["players"][0]["player"]=="Yassine Bounou"
    print("OK test_wc2022_pass_length")
if __name__=="__main__": main()
