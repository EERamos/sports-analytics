#!/usr/bin/env python3
"""Tests pieza 145: partido largo ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_long_match_next_round.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["pace_matches"]==27919 and m["next_round_rows"]==23297
    assert abs(m["long_prev"]["residual_pp"]-(-3.42))<0.05
    by={x["group"]:x for x in D["by_prev_minutes"]}
    assert by["Previo 180+ min"]["n"]==1706
    assert by["Previo <90 min"]["residual_pp"]>0>by["Previo 180+ min"]["residual_pp"]
    surf={x["group"]:x for x in D["by_surface"]}
    assert surf["Clay"]["min_per_game"]>surf["Grass"]["min_per_game"]
    diff={x["group"]:x for x in D["by_prev_diff"]}
    assert diff["60+ min más que rival"]["residual_pp"]<-4
    assert "tourney_date" in m["limit_label"]
    print("OK test_atp_long_match_next_round")
if __name__=="__main__": main()
