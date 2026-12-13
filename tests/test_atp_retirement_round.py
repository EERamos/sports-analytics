#!/usr/bin/env python3
"""Tests pieza 129: retiros/W-O ATP por ronda (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_retirement_round.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches_scheduled"]==32065 and m["retirements"]==877 and m["walkovers"]==195
    assert m["cutoff_tourney_date"]=="20260525"
    by={x["round"]:x for x in D["by_round"]}
    assert by["R128"]["wo"]==0 and abs(by["R128"]["ret_rate_started"]-0.0375)<0.001
    assert by["QF"]["incomplete_rate"]>by["F"]["incomplete_rate"]
    assert abs(by["QF"]["incomplete_rate"]-0.0484)<0.001 and abs(by["F"]["incomplete_rate"]-0.0136)<0.001
    assert sum(x["n"] for x in D["by_round"])==32065
    g={x["group"]:x for x in D["by_group"]}
    assert abs(g["Media (R16–QF)"]["share_of_all_wo"]-0.60)<0.001
    print("OK test_atp_retirement_round")
if __name__=="__main__": main()
