#!/usr/bin/env python3
"""Tests pieza 226: caída del despeje por marcador (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_score_state.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["punts_analyzed"]==11944 and m["hang_time_columns"]==[]
    assert sum(x["n"] for x in D["by_bucket"])==11944
    b={x["bucket"]:x for x in D["by_bucket"]}
    assert b["perdiendo15"]["final_resid"]==-1.8 and b["perdiendo15"]["gross_mean"]==48.7
    assert b["ganando1_7"]["touchback_resid_pp"]==1.36
    late=next(x for x in D["bucket_x_late"] if x["bucket"]=="perdiendo15" and x["late"]=="Q4/prórroga")
    assert late["final_resid"]==-2.24
    print("OK test_nfl_punt_landing_score_state")
if __name__=="__main__": main()
