#!/usr/bin/env python3
"""Tests pieza 88: rebote/segunda ocasión WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_rebound.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["shots_non_penalty"]==1430 and m["possessions_with_shot"]==1276
    assert m["multi_shot_possessions"]==134 and m["second_plus_shots"]==154
    g={x["group"]:x for x in D["by_order"]}
    assert g["2º o más (rebote)"]["n"]==154 and g["2º o más (rebote)"]["goals"]==18
    assert g["2º o más (rebote)"]["xg_per_shot"]>g["1er tiro de la posesión"]["xg_per_shot"]
    assert g["2º o más (rebote)"]["gmxg_per100"]<0
    p={x["group"]:x for x in D["by_prev"]}
    assert p["Tras atajada"]["xg_per_shot"]>p["Tras bloqueo"]["xg_per_shot"]
    assert p["Tras poste"]["goals"]==0
    gap={x["group"]:x for x in D["by_gap"]}
    assert gap["≤3 s tras el tiro previo"]["goals"]==15
    poss={x["group"]:x for x in D["by_possession"]}
    assert poss["Posesión de 2 tiros"]["goals_minus_xgsum_per100"]<poss["Posesión de 2 tiros"]["goals_minus_xgmax_per100"]<0
    assert D["teams"][0]["team"]=="France" and D["players"][0]["player"]=="Serge Gnabry"
    print("OK test_wc2022_rebound")
if __name__=="__main__": main()
