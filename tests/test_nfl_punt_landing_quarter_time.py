#!/usr/bin/env python3
"""Tests pieza 230: caída del despeje por cuarto y reloj (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_quarter_time.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["punts_analyzed"]==11944 and m["hang_time_columns"]==[]
    assert sum(x["n"] for x in D["by_quarter"])==11944
    assert sum(x["n"] for x in D["by_time"])==11944
    q={x["qtr"]:x for x in D["by_quarter"]}
    assert q[1]["gross_mean"]==47.3 and q[4]["gross_mean"]==46.5
    cross={x["group"]:x for x in D["quarter_x_late"]}
    assert cross["Q4 · últimos 2:00"]["gross_mean"]==44.9
    assert cross["Q4 · últimos 2:00"]["final_resid"]==0.93
    print("OK test_nfl_punt_landing_quarter_time")
if __name__=="__main__": main()
