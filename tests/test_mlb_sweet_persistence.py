#!/usr/bin/env python3
"""Tests pieza 83: persistencia sweet spot MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_sweet_persistence.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123430 and m["median_date"]=="2026-06-26"
    assert "Condicional a contacto" in m["limit_label"]
    t=D["temporal"]["metrics"]
    assert D["temporal"]["batters"]==218
    assert abs(t["sweet_share"]["r"]-0.265)<0.01
    assert t["ev_mean"]["r"]>0.7>t["sweet_share"]["r"]
    assert t["angle_mean"]["r"]>t["xwoba"]["r"]>t["sweet_share"]["r"]
    assert D["monthly"]["pairs"]==975
    assert D["monthly"]["metrics"]["sweet_share"]["r"]<t["sweet_share"]["r"]
    q=D["quintiles"]
    assert q[4]["sweet_h1"]>q[4]["sweet_h2"]>q[0]["sweet_h2"]>q[0]["sweet_h1"]
    assert D["pitchers_persistence"]["metrics"]["sweet_share"]["r"]<0.2
    assert D["pitchers_persistence"]["metrics"]["angle_mean"]["r"]>0.6
    print("OK test_mlb_sweet_persistence")
if __name__=="__main__": main()
