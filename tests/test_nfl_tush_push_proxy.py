#!/usr/bin/env python3
"""Tests pieza 122: tush push proxy NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_tush_push.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["plays"]==8816 and m["sneaks"]==1151
    c={x["group"]:x for x in D["by_cat"]}
    proxy=c["Proxy tush push (sneak U + 2+ atrás)"]
    assert proxy["n"]==544 and proxy["conv_pct"]>0.81
    assert abs(proxy["conv_pct"]-c["QB sneak (resto)"]["conv_pct"])<0.02
    assert c["Carrera sin sneak"]["conv_pct"]<0.70 and c["Pase"]["conv_pct"]<0.56
    assert D["teams"][0]["team"]=="PHI" and D["teams"][0]["proxy_n"]==99
    print("OK test_nfl_tush_push_proxy")
if __name__=="__main__": main()
