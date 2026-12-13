#!/usr/bin/env python3
"""Tests pieza 38: prórroga NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_overtime.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["ot_games"]==102 and m["has_coin_toss_column"] is False
    o=m["overall"]
    assert o["fp_wins"]==60 and o["ties"]==5 and abs(o["fp_win_rate_no_ties"]-0.619)<0.001
    assert o["obs_score"]>o["exp_wp"]
    assert sum(g["n"] for g in D["by_era"])==102
    assert sum(g["n"] for g in D["by_first_drive"])==102
    drive={g["group"]:g for g in D["by_first_drive"]}
    assert drive["Touchdown"]["fp_wins"]==22 and drive["Touchdown"]["n"]==23
    assert drive["Punt"]["fp_win_rate"]<0.5<drive["Field goal"]["fp_win_rate"]
    td={(t["era"],t["season_type"]):t for t in D["td_first_walkoff"]}
    assert td[("2021","REG")]["ended_immediately"]==4
    assert td[("2022-24","REG")]["ended_immediately"]==9
    assert td[("2025-26","REG")]["ended_immediately"]==0 and td[("2025-26","REG")]["fp_wins"]==8
    assert len(D["games"])==102
    print("OK test_nfl_overtime")
if __name__=="__main__": main()
