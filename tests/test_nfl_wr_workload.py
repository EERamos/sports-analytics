#!/usr/bin/env python3
"""Tests pieza 162: carga WR y semana siguiente NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_wr_workload.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["pairs"]==7611
    assert all(v["missing_game_date"]==0 for v in m["date_check"].values())
    b={x["group"]:x for x in D["by_prev_targets"]}
    assert sum(x["n"] for x in D["by_prev_targets"])==7611
    assert b["14+ targets"]["next_targets"]>b["0–4 targets"]["next_targets"]
    assert b["0–4 targets"]["diff_vs_season"]>b["14+ targets"]["diff_vs_season"]
    print("OK test_nfl_wr_workload")
if __name__=="__main__": main()
