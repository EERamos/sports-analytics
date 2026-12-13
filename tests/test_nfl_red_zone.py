#!/usr/bin/env python3
"""Tests pieza 26: zona roja NFL (JSON generado, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_red_zone.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["red_zone_plays"]==29023
    bands=("16-20","11-15","6-10","1-5")
    assert sum(D["by_band"][b]["plays"] for b in bands)==29023
    assert sum(D["by_down"][d]["plays"] for d in "1234")==29023
    bt=D["by_band_and_type"]
    for b in bands+("goal_to_go",):
        assert bt[b+"_pass"]["plays"]+bt[b+"_run"]["plays"]==D["by_band"][b]["plays"]
    # pase gana fuera de la 10, carrera dentro
    assert bt["11-15_pass"]["epa_per_play"]>bt["11-15_run"]["epa_per_play"]
    assert bt["1-5_run"]["epa_per_play"]>0>bt["1-5_pass"]["epa_per_play"]
    assert bt["goal_to_go_run"]["epa_per_play"]-bt["goal_to_go_pass"]["epa_per_play"]>0.1
    assert bt["goal_to_go_pass"]["turnover_pct"]>3*bt["goal_to_go_run"]["turnover_pct"]
    dr=D["drives"]
    assert dr["red_zone_drives"]==10110 and sum(dr["results"].values())==10110
    assert abs(dr["td_pct"]-0.5849)<0.001
    assert dr["by_entry_band"]["1-5"]["td_pct"]>dr["by_entry_band"]["16-20"]["td_pct"]
    assert D["team_seasons_min80"][0]["team"]=="SF"
    assert D["qb_seasons_min80_passes"][0]["qb"]=="J.Burrow"
    assert 0<D["persistence_team"]["epa_per_play_corr"]<0.4
    print("OK test_nfl_red_zone")
if __name__=="__main__": main()
