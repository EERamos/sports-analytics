#!/usr/bin/env python3
"""Tests pieza 61: ranking vs Elo ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_rank_vs_elo.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["eval_matches"]==28455 and "CC BY-NC-SA" in m["source"]
    h=D["headline"]
    assert h["rank_accuracy"]>h["elo_accuracy"]>0.63
    assert h["disagree_n"]==5299 and abs(h["disagree_elo_win_pct"]-0.5)<0.02
    g={x["group"]:x for x in D["disagree_by_gap"]}
    assert g["Brecha Elo 150+"]["elo_pick_win_pct"]>0.6
    assert g["Brecha Elo 0-25"]["elo_pick_win_pct"]<0.47
    assert D["active_pool"]==143
    assert D["overvalued"][0]["player"]=="Adrian Mannarino"
    print("OK test_atp_rank_vs_elo")
if __name__=="__main__": main()
