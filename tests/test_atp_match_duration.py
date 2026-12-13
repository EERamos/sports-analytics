#!/usr/bin/env python3
"""Tests pieza 141: duración ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_match_duration.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==27919
    assert abs(m["overall"]["minutes_median"]-107)<0.1
    assert abs(m["overall"]["over180_pct"]-0.0714)<0.002
    assert 0.89<m["minutes_coverage_completed"]<0.92
    fmt={x["group"]:x for x in D["by_format"]}
    assert fmt["Best-of-5"]["over180_pct"]>0.30 and fmt["Best-of-3"]["over180_pct"]<0.02
    assert abs(m["proxy"]["bo3_games"]["r2"]-0.789)<0.005
    assert sum(x["n"] for x in D["by_games"])==27919
    print("OK test_atp_match_duration")
if __name__=="__main__": main()
