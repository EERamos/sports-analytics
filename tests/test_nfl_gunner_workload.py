#!/usr/bin/env python3
"""Tests pieza 198: carga gunner proxy (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_gunner_workload.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["pairs"]==8706 and m["st_player_games"]==12510 and m["pbp_columns"]==372
    assert m["counts"]["st_tackle_credits"]==15646 and m["counts"]["st_plays"]==27771
    a={x["group"]:x for x in D["by_prev_st"]}
    assert a["3+ tackles ST"]["next_st_tackles"]==1.35
    assert a["3+ tackles ST"]["next_repeat_2plus_pct"]==0.2685
    assert a["1 tackle ST previo"]["next_repeat_2plus_pct"]==0.2217
    assert D["leaders"][0]["name"]=="N.Bellore" and D["leaders"][0]["st_tackles"]==71
    print("OK test_nfl_gunner_workload")
if __name__=="__main__": main()
