#!/usr/bin/env python3
"""Tests pieza 146: hurry-up NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_hurry_up_tempo_state.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["plays"]==192048 and m["tempo_plays"]==113485
    by={x["group"]:x for x in D["by_state"]}
    assert abs(by["Perdiendo · últimos 2:00"]["fast_pct"]-0.2092)<0.001
    assert by["Ganando 1–8 · últimos 5:00"]["tempo_median"]>50
    hurry={x["group"]:x for x in D["by_tempo_hurry"]}
    assert hurry["Perdiendo · ≤25 s"]["epa_per_play"]>hurry["Perdiendo · 35+ s"]["epa_per_play"]
    yr={x["group"]:x for x in D["by_year"]}
    assert yr["2021"]["tempo_n"]==0 and yr["2026"]["tempo_n"]>0
    assert D["teams_hurry"][0]["team"]=="DAL"
    print("OK test_nfl_hurry_up_tempo_state")
if __name__=="__main__": main()
