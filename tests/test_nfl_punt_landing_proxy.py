#!/usr/bin/env python3
"""Tests pieza 214: hang time hueco + caída proxy (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_proxy.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["pbp_columns"]==372 and m["hang_time_columns"]==[]
    assert m["punts_analyzed"]==11944
    assert sum(x["n"] for x in D["by_landing"])==11944
    assert m["validation"]["inside20_landing_1_20_pct"]==0.9974
    lg={x["group"]:x for x in D["by_landing"]}
    assert lg["Caída 1–5"]["final_yardline100_mean"]==6.5
    assert lg["En la endzone (≤0)"]["touchback_pct"]==0.9898
    assert D["punters"][0]["punter"]=="R.Rehkow"
    print("OK test_nfl_punt_landing_proxy")
if __name__=="__main__": main()
