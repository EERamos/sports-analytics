#!/usr/bin/env python3
"""Tests pieza 44: calibración xG WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_xg_calibration.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==64 and m["shots"]==1453 and m["shot_goals"]==169
    assert m["own_goals_no_shot"]==3 and m["tournament_goals_scoreboard"]==172
    np=m["nonpen"]
    assert np["shots"]==1430 and np["goals"]==152 and abs(np["xg"]-137.88)<0.05
    assert np["brier"]<np["brier_base"] and abs(np["brier_skill"]-0.198)<0.01
    assert np["log_loss"]<np["log_loss_base"]
    assert m["penalties"]["shots"]==23 and m["penalties"]["goals"]==17
    dec=D["deciles_nonpen"]
    assert sum(d["shots"] for d in dec)==1430 and sum(d["goals"] for d in dec)==152
    assert dec[8]["goals"]==34 and dec[8]["z"]>1.8
    assert all(abs(d["z"])<2.1 for d in dec)
    body={b["group"]:b for b in D["by_body"]}
    assert body["Pie izquierdo"]["obs_minus_exp"]>10
    assert sum(b["shots"] for b in D["by_body"])==1430
    assert D["teams"][0]["team"]=="Netherlands"
    assert D["teams"][-1]["team"]=="Belgium"
    assert D["players_min12"][0]["player"].startswith("Kylian")
    print("OK test_wc2022_xg_calibration")
if __name__=="__main__": main()
