#!/usr/bin/env python3
"""Tests pieza 137: dependencia del primer set ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_first_set_path.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==30909
    o=m["overall"]; assert abs(o["a_win_pct"]-0.8034)<0.001
    assert abs(o["a_expected"]-0.5553)<0.001 and abs(o["resid_pp"]-24.8)<0.2
    f={x["group"]:x for x in D["by_format"]}
    assert f["Bo3"]["n"]==24773 and f["Bo5"]["n"]==6136
    assert f["Bo3"]["a_win_pct"]>f["Bo5"]["a_win_pct"]
    g={x["group"]:x for x in D["by_gap"]}
    assert abs(g["A no favorito Elo -200-"]["a_win_pct"]-0.537)<0.001
    assert D["players_comeback"][0]["player"]=="Novak Djokovic"
    assert abs(D["players_comeback"][0]["win_after_lost_first"]-0.5034)<0.001
    print("OK test_atp_first_set_path")
if __name__=="__main__": main()
