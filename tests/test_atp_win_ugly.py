#!/usr/bin/env python3
"""Tests pieza 105: win ugly ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_win_ugly.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==27058 and m["winner_fewer_points"]==1310
    assert abs(m["winner_fewer_points_pct"]-0.0484)<0.0001
    assert sum(x["n"] for x in D["winner_tpw_dist"])==27058
    assert m["persistence"]["index_r"]<m["persistence"]["tpw_r"]
    assert D["quintiles_tpw"][-1]["win_pct"]>D["quintiles_tpw"][0]["win_pct"]+0.3
    assert abs(D["quintiles_index"][-1]["next_win_pct"]-D["quintiles_index"][0]["next_win_pct"])<0.03
    assert D["players_efficient"][0]["win_ugly_index"]>0.06
    assert D["players_inefficient"][0]["win_ugly_index"]<-0.09
    print("OK test_atp_win_ugly")
if __name__=="__main__": main()
