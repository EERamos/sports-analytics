#!/usr/bin/env python3
"""Tests pieza 282: caída ronda de playoff x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_playoff_round_origin.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["reg_2021_2025"]==10469 and D["meta"]["post_2021_2025"]==472
    assert D["meta"]["small_cells"]==11
    by={x["round"]:x for x in D["by_round"]}
    assert by["WC"]["n"]==213 and by["DIV"]["n"]==139 and by["CONF"]["n"]==71 and by["SB"]["n"]==49
    assert by["CONF"]["final_resid"]==2.72
    p={x["origin"]:x for x in D["pool_contrasts"]}
    assert p["medio"]["final_tardio_menos_temprano"]==5.37
    assert p["pin"]["final_tardio_menos_temprano"]==-1.01
    k={(x["round"],x["origin"]):x for x in D["contrasts"]}
    assert k[("DIV","pin")]["final_round_menos_reg"]==-4.21 and k[("SB","pin")]["n_round"]==6
    print("OK test_nfl_punt_landing_playoff_round_origin")
if __name__=="__main__": main()
