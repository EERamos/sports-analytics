#!/usr/bin/env python3
"""Tests pieza 104: pases progresivos WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_progressive_passes.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["passes"]==47040 and m["progressive"]==12685
    assert m["line_break_proxy"]==8159 and m["through_balls"]==75
    g={x["group"]:x for x in D["groups"]}
    assert g["Through ball completo"]["xg_after"]>5*g["Progresivo (dx>=10)"]["xg_after"]
    assert g["Entra al área (progresivo)"]["goal_pct"]>g["Hacia atrás (dx<0)"]["goal_pct"]
    z={x["group"]:x for x in D["zones"]}
    assert z["Inicio último tercio (x>=80)"]["xg_after"]>3*z["Inicio tercio propio (x<40)"]["xg_after"]
    assert D["teams"][0]["team"]=="Spain"
    assert D["players"][0]["player"]=="Joško Gvardiol"
    print("OK test_wc2022_progressive_passes")
if __name__=="__main__": main()
