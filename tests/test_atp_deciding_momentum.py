#!/usr/bin/env python3
"""Tests pieza 37: momentum set decisivo ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_deciding_momentum.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["deciding"]==10036 and m["cutoff"]=="20260525"
    assert abs(m["overall"]["resid_pp"]-2.67)<0.05 and m["overall"]["obs"]>m["overall"]["exp"]
    assert abs(m["first_set_winner_wins_decider_bo3"]-0.4724)<0.001
    margin={g["group"]:g for g in D["by_margin"]}
    assert margin["6-2"]["resid_pp"]>margin["7-6 (tiebreak)"]["resid_pp"]>0
    assert sum(g["n"] for g in D["by_margin"])==10036
    assert sum(g["n"] for g in D["by_best_of"])==10036
    surf={g["group"]:g for g in D["by_surface"]}
    assert surf["Hard"]["resid_pp"]>surf["Clay"]["resid_pp"]
    fav={g["group"]:g for g in D["by_fav"]}
    assert fav["favorito"]["resid_pp"]<0<fav["no favorito"]["resid_pp"]
    assert sum(g["n"] for g in D["bo5_path"])==1224
    assert D["players_min50"][0]["player"]=="Alexander Bublik"
    print("OK test_atp_deciding_momentum")
if __name__=="__main__": main()
