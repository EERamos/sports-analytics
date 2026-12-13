#!/usr/bin/env python3
"""Tests pieza 170: carga TE semana siguiente NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_te_workload.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["pairs"]==4059 and m["te_targets_reg"]==21917
    assert sum(x["n"] for x in D["by_prev_targets"])==4059
    b={x["group"]:x for x in D["by_prev_targets"]}
    assert b["10+ targets"]["next_targets"]>b["0–3 targets"]["next_targets"]
    assert b["10+ targets"]["diff_vs_season"]>0
    assert b["10+ targets"]["share_next_8plus"]>0.4
    print("OK test_nfl_te_workload")
if __name__=="__main__": main()
