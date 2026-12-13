#!/usr/bin/env python3
"""Tests pieza 178: carga pass rusher proxy (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_pass_rusher_workload.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["pairs"]==9466 and m["pbp_columns"]==372
    assert m["snap_like_columns"]==[]
    b={x["group"]:x for x in D["by_prev_pressure"]}
    assert b["4+ créditos"]["next_pressure"]==2.37
    assert b["4+ créditos"]["next_pressure"]>b["1 crédito"]["next_pressure"]
    assert sum(x["n"] for x in D["by_prev_pressure"])==9466
    assert D["players"][0]["name"]=="Nick Bosa"
    print("OK test_nfl_pass_rusher_workload")
if __name__=="__main__": main()
