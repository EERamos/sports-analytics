#!/usr/bin/env python3
"""Tests pieza 81: tiebreak final ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_final_tiebreak.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["cutoff"]=="2026-05-25" and m["deciding_sets"]==9306
    assert m["super_tiebreak_bracket_matches"]==68
    assert "Laver/Davis" in m["limit_label"]
    k={x["group"]:x for x in D["by_kind"]}
    assert sum(x["n"] for x in D["by_kind"])==9306
    assert k["Tiebreak final"]["n"]==1628
    assert k["Tiebreak final"]["fav_win_pct"]<k["Normal"]["fav_win_pct"]
    assert k["Tiebreak final"]["resid_per100"]<k["Normal"]["resid_per100"]<0
    lv={x["group"]:x for x in D["by_level"]}
    assert lv["Grand Slam · tiebreak final"]["fav_win_pct"]<0.5
    assert lv["Grand Slam · tiebreak final"]["resid_per100"]<lv["Masters 1000 · tiebreak final"]["resid_per100"]
    assert D["slam_era"][1]["loser_pts_mean"]>D["slam_era"][0]["loser_pts_mean"]
    assert D["players"][-1]["player"]=="Gael Monfils"
    print("OK test_atp_final_tiebreak")
if __name__=="__main__": main()
