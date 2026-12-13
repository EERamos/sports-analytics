#!/usr/bin/env python3
"""Tests pieza 34: two-minute drill NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_two_minute.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["window_plays"]==22517 and m["q2_plays"]+m["q4_plays"]==22517
    assert m["drill_q4_losing_1_8_plays"]==3707
    assert sum(r["plays"] for r in D["by_diff_q4"])==m["q4_plays"]
    assert sum(r["plays"] for r in D["by_clock_drill"])==3707
    assert sum(r["plays"] for r in D["by_timeouts_drill"])==3707
    pvr={r["play_type"]:r for r in D["pass_vs_run_drill"]}
    assert pvr["run"]["epa_per_play"]>0.15>pvr["pass"]["epa_per_play"]
    clock={r["bin"]:r for r in D["by_clock_drill"]}
    assert clock["30-0"]["epa_per_play"]<0<clock["120-91"]["epa_per_play"]
    assert clock["30-0"]["turnover_rate"]>0.09
    assert D["drill_q4_losing_1_8"]["turnover_rate"]>2*D["outside"]["turnover_rate"]
    dr=D["drives_q4_drill"]
    assert dr["drives"]==810 and 0.35<dr["score_share"]<0.43
    assert abs(sum(v["share"] for v in dr["results"].values())-1)<0.01
    assert D["qb_drill_min60"][0]["qb"]=="D.Prescott"
    assert all(r["plays"]>=60 for r in D["qb_drill_min60"])
    print("OK test_nfl_two_minute")
if __name__=="__main__": main()
