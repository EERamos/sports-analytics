#!/usr/bin/env python3
"""Tests pieza 47: platoon MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_platoon.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123382 and m["date_max"]=="2026-09-27"
    assert "condicional" in m["limits"].lower() or "Condicional" in m["limits"]
    lg=m["league"]
    assert abs(lg["platoon_edge_xwoba"]-0.017)<0.002
    assert lg["opposite"]["bip"]+lg["same_side"]["bip"]==123382
    cells={(c["stand"],c["throws"]):c for c in D["cells"]}
    assert sum(c["bip"] for c in D["cells"])==123382
    assert cells[("L","L")]["xwoba"]==min(c["xwoba"] for c in D["cells"])
    assert cells[("L","R")]["xwoba"]>cells[("R","L")]["xwoba"]>cells[("R","R")]["xwoba"]
    by={b["stand"]:b for b in D["by_stand"]}
    assert by["L"]["gap_vs_r_minus_vs_l"]>0.02>abs(by["R"]["gap_vs_r_minus_vs_l"])
    assert m["switch_observable"]==44 and len(D["switch_hitters"])==44
    assert D["batters_min200"][0]["player"]=="Mayo, Coby"
    assert all(b["bip"]>=200 for b in D["batters_min200"])
    print("OK test_mlb_platoon")
if __name__=="__main__": main()
