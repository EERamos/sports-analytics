#!/usr/bin/env python3
"""Tests pieza 42: goles de campo NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_field_goals.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["attempts"]==6412 and m["made"]==5466 and m["cutoff"]=="2026-12-10"
    assert m["results"]=={"made":5466,"missed":827,"blocked":119}
    assert abs(m["pred"]["50"]-0.7337)<0.001 and abs(m["pred"]["60"]-0.5811)<0.001
    assert m["pred"]["30"]>m["pred"]["40"]>m["pred"]["50"]>m["pred"]["60"]
    assert m["beta_per_season_adj_dist"]>0 and m["pred_no_blocked_50"]>m["pred"]["50"]
    assert sum(b["n"] for b in D["buckets"])==6412
    assert sum(s["n"] for s in D["seasons"])==6412
    assert m["weather_coverage"]["outdoors_with_wind"]==3316
    assert D["kickers_min50"][0]["kicker"]=="C.Dicker"
    assert D["kickers_min50"][-1]["kicker"]=="J.Moody"
    print("OK test_nfl_field_goals")
if __name__=="__main__": main()
