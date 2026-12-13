#!/usr/bin/env python3
"""Tests pieza 182: carga secundaria proxy (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_secondary_workload.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["pairs"]==5262 and m["pbp_columns"]==372
    assert m["defender_like_columns"]==[] and m["snap_like_columns"]==[]
    assert sum(x["n"] for x in D["by_prev_credits"])==5262
    b={x["group"]:x for x in D["by_prev_credits"]}
    assert b["3+ créditos"]["next_credits"]==1.64 and b["1 crédito"]["next_credits"]==1.58
    assert D["players"][0]["name"]=="Trevon Diggs"
    print("OK test_nfl_secondary_workload")
if __name__=="__main__": main()
