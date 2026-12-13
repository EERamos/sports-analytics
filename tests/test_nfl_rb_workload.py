#!/usr/bin/env python3
"""Tests pieza 158: carga RB y semana siguiente NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_rb_workload.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["pairs"]==5083
    assert all(v["missing_game_date"]==0 for v in m["date_check"].values())
    b={x["group"]:x for x in D["by_prev_touches"]}
    assert sum(x["n"] for x in D["by_prev_touches"])==5083
    assert b["25+ touches"]["next_touches"]>b["0–9 touches"]["next_touches"]
    assert b["0–9 touches"]["diff_vs_season"]>b["25+ touches"]["diff_vs_season"]
    print("OK test_nfl_rb_workload")
if __name__=="__main__": main()
