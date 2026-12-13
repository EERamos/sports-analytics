#!/usr/bin/env python3
"""Tests pieza 174: carga defensiva NFL proxy (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_defensive_workload.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["pairs"]==49348 and m["pbp_columns"]==372
    assert m["snap_like_columns"]==[]
    assert m["field_counts_reg"]["solo_tackle_1_player_id"]==112098
    b={x["group"]:x for x in D["by_prev_tackles"]}
    assert b["9+ tackles"]["next_tackles"]==6.9
    assert b["9+ tackles"]["diff_vs_season"]==0.02
    assert b["9+ tackles"]["next_tackles"]>b["1–2 tackles"]["next_tackles"]
    g={x["group"]:x for x in D["by_group"]}
    assert g["DL"]["next_epa_per_credit"]<g["DB"]["next_epa_per_credit"]
    print("OK test_nfl_defensive_workload")
if __name__=="__main__": main()
