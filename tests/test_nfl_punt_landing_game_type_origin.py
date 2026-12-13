#!/usr/bin/env python3
"""Tests pieza 278: caída tipo de partido x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_game_type_origin.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["reg_2021_2025"]==10469 and D["meta"]["post_2021_2025"]==472
    assert D["meta"]["reg_2026_parcial_excluido"]==1475
    assert D["meta"]["type_counts"]["2026_POST"]==0
    c={x["origin"]:x for x in D["contrasts"]}
    assert c["pin"]["final_post_menos_reg"]==-1.04 and c["pin"]["n_post"]==81
    assert c["medio"]["final_post_menos_reg"]==-0.41
    assert c["bombazo"]["final_post_menos_reg"]==1.11
    assert c["bombazo"]["landing_post_menos_reg"]==1.86
    assert D["interaction"]["final_interaction"]==2.15
    print("OK test_nfl_punt_landing_game_type_origin")
if __name__=="__main__": main()
