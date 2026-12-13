#!/usr/bin/env python3
"""Tests pieza 166: carga QB dropbacks semana siguiente NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_qb_workload.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["pairs"]==2863 and m["dropbacks_reg"]==116291
    assert sum(x["n"] for x in D["by_prev_dropbacks"])==2863
    b={x["group"]:x for x in D["by_prev_dropbacks"]}
    assert b["45+ dropbacks"]["next_dropbacks"]>b["<25 dropbacks"]["next_dropbacks"]
    assert abs(b["45+ dropbacks"]["diff_vs_season"])<0.01
    print("OK test_nfl_qb_workload")
if __name__=="__main__": main()
