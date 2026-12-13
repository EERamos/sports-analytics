#!/usr/bin/env python3
"""Tests pieza 58: garbage time NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_garbage_time.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["plays"]==192048
    assert sum(r["n"] for r in D["by_wp"])==192048
    s=D["summary"]
    assert 0.14<s["garbage_share_plays"]<0.16
    assert s["losing_big"]["epa_per"]<s["neutral"]["epa_per"]-0.05
    assert s["losing_big"]["pass_rate"]>0.75>s["winning_big"]["pass_rate"]
    assert s["losing_big"]["int_rate_pass"]>s["neutral"]["int_rate_pass"]
    q=D["qb_context"]; assert q["losing_big"]["epa_per"]<-0.05<q["neutral"]["epa_per"]
    assert D["qbs"][0]["garbage_yards_share"]>0.3
    print("OK test_nfl_garbage_time")
if __name__=="__main__": main()
