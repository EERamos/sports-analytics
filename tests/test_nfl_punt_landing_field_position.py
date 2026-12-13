#!/usr/bin/env python3
"""Tests pieza 234: caída por banda de origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_field_position.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["punts_analyzed"]==11944 and m["hang_time_columns"]==[]
    assert sum(x["n"] for x in D["by_band"])==11944
    b={x["band"]:x for x in D["by_band"]}
    assert b["Origen 41–50"]["inside10_pct"]==0.511 and b["Origen 41–50"]["final_mean"]==22.3
    assert b["Origen 31–40"]["touchback_pct"]==0.2511 and b["Origen 31–40"]["n"]==223
    print("OK test_nfl_punt_landing_field_position")
if __name__=="__main__": main()
