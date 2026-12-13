#!/usr/bin/env python3
"""Tests pieza 49: tiebreaks ATP a fondo (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_tiebreak_deep.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["tiebreaks"]==15238 and m["cutoff_tourney_date"]=="20260525"
    assert m["aggregate_only"] is True and "mini-breaks" in m["limits"]
    assert sum(r["n"] for r in D["margin_distribution"])==15238
    assert abs(D["margin_distribution"][-1]["share"]-0.233)<0.01
    cal=D["calibration_deciles"]
    assert sum(r["n"] for r in cal)==15238
    assert cal[0]["observed"]<cal[0]["expected"]<cal[-1]["expected"]<cal[-1]["observed"]
    assert m["brier_expected_model"]<0.25
    p={r["player"]:r for r in D["players_min40"]}
    assert p["Novak Djokovic"]["tiebreaks"]==264 and p["Novak Djokovic"]["residual_per100"]>8
    assert D["players_min40"][0]["player"]=="Learner Tien"
    assert abs(m["persistence"]["residual_split_half_r"])<0.1
    assert m["persistence"]["raw_split_half_r"]>m["persistence"]["residual_split_half_r"]
    print("OK test_atp_tiebreak_deep")
if __name__=="__main__": main()
