#!/usr/bin/env python3
"""Tests pieza 82: pase pantalla NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_screen.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["screens"]==8390 and m["attempts_with_ftn"]==90876
    assert "FTN" in m["limit_label"]
    c={x["group"]:x for x in D["comparison"]}
    assert sum(x["n"] for x in D["comparison"])==90876
    s=c["Screen (FTN)"]; short=c["No-screen corto (air ≤5)"]
    assert s["comp_pct"]>short["comp_pct"] and s["epa"]<short["epa"]
    assert s["yac_per_comp"]>9 and s["air_mean"]<0
    assert s["negative_pct"]>5*short["negative_pct"]
    b={x["group"]:x for x in D["blitz_cut"]}
    assert b["Screen vs blitz"]["epa"]>b["Screen sin blitz"]["epa"]
    assert b["Screen vs blitz"]["yac_over_expected"]>1
    loc={x["group"]:x for x in D["by_location"]}
    assert loc["Screen · middle"]["epa"]<loc["Screen · left"]["epa"]
    assert D["receivers"][0]["receiver"]=="D.Henry"
    assert D["persistence"]["pairs"]==127
    print("OK test_nfl_screen")
if __name__=="__main__": main()
