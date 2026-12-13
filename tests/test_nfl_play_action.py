#!/usr/bin/env python3
"""Tests pieza 30: play-action NFL FTN (JSON generado, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_play_action.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["charted_pass_plays"]==90163 and m["join_coverage"]==1.0
    assert m["date_min"]=="2022-09-08" and m["date_max"]=="2026-12-10"
    g=D["groups"]
    assert g["play_action"]["plays"]+g["no_play_action"]["plays"]==90163
    assert g["play_action"]["plays"]==19810
    assert g["play_action"]["epa_per_play"]>0.08>0>g["no_play_action"]["epa_per_play"]
    assert g["play_action"]["epa_adj_context"]>0.03>0>g["no_play_action"]["epa_adj_context"]
    assert g["play_action"]["sack_pct"]<g["no_play_action"]["sack_pct"]
    assert g["play_action"]["int_pct"]<g["no_play_action"]["int_pct"]
    assert abs(g["all"]["pa_share"]-0.2197)<0.001
    bd=D["by_down"]
    assert sum(bd[f"{d}_{t}"]["plays"] for d in "1234" for t in ("pa","no_pa"))==90163
    assert bd["1_pa"]["plays"]>bd["3_pa"]["plays"]*5
    assert bd["3_pa"]["epa_adj_context"]>bd["1_pa"]["epa_adj_context"]>0
    bf=D["by_formation"]
    assert bf["shotgun_pa"]["epa_per_play"]>0.05>bf["shotgun_no_pa"]["epa_per_play"]
    assert D["team_seasons_min150"][0]["team"]=="ATL"
    assert D["qb_seasons_pa_min60"][0]["qb"]=="B.Purdy"
    assert 0<D["persistence_team"]["pa_share_corr"]<0.5
    print("OK test_nfl_play_action")
if __name__=="__main__": main()
