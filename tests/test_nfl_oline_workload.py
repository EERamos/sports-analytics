#!/usr/bin/env python3
"""Tests pieza 186: carga línea ofensiva proxy (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_oline_workload.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["pairs"]==2914 and m["pbp_columns"]==372
    assert m["snap_like_columns"]==[] and "sack_player_id" in m["sack_like_columns"]
    assert m["field_counts_reg"]["ol_penalty_credited"]==5309
    assert sum(x["n"] for x in D["by_prev_plays"])==2914
    assert D["by_prev_plays"][-1]["next_sack_rate"]<D["by_prev_plays"][0]["next_sack_rate"]
    assert D["by_prev_sacks"][-1]["next_sack_rate"]==0.0742
    assert D["leaders"][0]["name"]=="Jawaan Taylor" and D["leaders"][0]["ol_penalties"]==65
    print("OK test_nfl_oline_workload")
if __name__=="__main__": main()
