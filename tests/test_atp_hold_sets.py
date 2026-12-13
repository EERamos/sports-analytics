#!/usr/bin/env python3
"""Tests pieza 85: hold ATP por sets jugados (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_hold_sets.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==27035 and "IMPOSIBLES" in m["limit_label"]
    assert abs(m["league"]["hold_pct"]-0.7935)<0.001
    s={x["group"]:x for x in D["by_sets"]}
    assert s["Bo3 · 3 sets"]["hold_pct"]>s["Bo3 · 2 sets"]["hold_pct"]
    assert s["Bo5 · 5 sets"]["hold_pct"]>s["Bo5 · 3 sets"]["hold_pct"]
    surf={x["group"]:x for x in D["by_surface"]}
    assert surf["Hierba"]["hold_pct"]>surf["Dura"]["hold_pct"]>surf["Arcilla"]["hold_pct"]
    assert D["players"][0]["player"]=="John Isner"
    assert D["persistence"]["pairs"]==944 and D["persistence"]["hold_year_corr"]>0.7
    print("OK test_atp_hold_sets")
if __name__=="__main__": main()
