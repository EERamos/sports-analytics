#!/usr/bin/env python3
"""Tests pieza 46: conversión de dos puntos NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_two_point.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["opportunities"]==8111 and m["cutoff"]=="2026-12-10"
    assert m["two"]["attempts"]==782 and m["two"]["success"]==377
    assert abs(m["two"]["rate"]-0.4821)<0.001 and abs(m["xp"]["rate"]-0.9509)<0.001
    assert m["ev_two_points"]>m["ev_xp_points"]
    assert abs(m["breakeven_p2"]-0.4754)<0.001
    assert abs(m["fg_model_pred_33yd"]-0.9465)<0.002
    play={p["group"]:p for p in D["by_play_type"]}
    assert play["Carrera"]["rate"]>0.58 and play["Pase"]["rate"]<0.45
    assert play["Carrera"]["attempts"]+play["Pase"]["attempts"]==782
    diff={d["group"]:d for d in D["by_diff"]}
    assert diff["Abajo 2"]["attempt_rate"]>0.8 and diff["Arriba 1"]["attempt_rate"]>0.8
    assert diff["Abajo 1"]["attempt_rate"]<0.05
    assert sum(d["opportunities"] for d in D["by_diff"])==8111
    assert D["by_time"][0]["attempt_rate"]<0.05<D["by_time"][2]["attempt_rate"]
    assert sum(s["two_attempts"] for s in D["by_season"])==782
    assert D["teams_min10"][0]["team"]=="TEN"
    print("OK test_nfl_two_point")
if __name__=="__main__": main()
