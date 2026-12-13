#!/usr/bin/env python3
"""Tests pieza 86: tercer down NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_third_down.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["plays"]==39552
    c={x["dist"]:x for x in D["curve"]}
    assert sum(x["n"] for x in D["curve"])==39552
    assert c[1]["conv_pct"]>c[3]["conv_pct"]>c[7]["conv_pct"]>c[15]["conv_pct"]
    assert abs(c[1]["conv_pct"]-0.6926)<0.001 and abs(c[15]["conv_pct"]-0.0989)<0.001
    b={x["group"]:x for x in D["bands"]}
    assert b["3º y 7–9 · carrera"]["conv_pct"]>b["3º y 7–9 · pase"]["conv_pct"]
    assert b["3º y 10+ · pase"]["conv_pct"]>b["3º y 10+ · carrera"]["conv_pct"]
    assert D["qbs"][0]["qb"]=="B.Purdy" and D["teams"][0]["team"]=="BUF"
    assert D["team_season_persistence"]["pairs"]==160
    print("OK test_nfl_third_down")
if __name__=="__main__": main()
