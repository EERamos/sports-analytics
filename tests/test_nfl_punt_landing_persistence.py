#!/usr/bin/env python3
"""Tests pieza 218: persistencia de la caída por punter (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_persistence.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["punts_analyzed"]==11944 and m["hang_time_columns"]==[]
    assert m["pbp_columns"]==372 and m["punters_qualified"]==42
    p={(x["kind"],x["key"]):x for x in D["persistence"]}
    assert p[("Split-half (alternos)","landing_resid")]["r"]==0.8
    assert p[("Año a año","landing_resid")]["r"]==0.504
    assert p[("Año a año","final_resid")]["r"]==0.013
    assert D["punters"][0]["punter"]=="R.Stonehouse"
    assert D["punters"][0]["landing_resid"]==-4.56
    assert D["punters"][-1]["punter"]=="P.Harvin"
    print("OK test_nfl_punt_landing_persistence")
if __name__=="__main__": main()
