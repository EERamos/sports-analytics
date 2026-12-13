#!/usr/bin/env python3
"""Tests pieza 326: caída internacional x pool de estadio (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_international_stadium_pool_origin.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["intl_n"]==197 and m["intl_games"]==24
    assert m["stadium_pool_small_cells"]==4 and m["stadium_pool_origin_small_cells"]==12
    P={p["pool"]:p for p in D["stadium_pools"]}
    assert sum(p["n"] for p in P.values())==197
    assert P["tottenham"]["n"]==87 and P["tottenham"]["final_intl_menos_home"]==-2.07
    assert P["wembley"]["n"]==36 and P["wembley"]["final_intl_menos_home"]==-4.05
    assert P["frankfurt"]["n"]==22 and P["frankfurt"]["final_intl_menos_home"]==-0.77
    assert P["resto"]["n"]==52 and P["resto"]["stadiums"]==7
    assert P["resto"]["final_intl_menos_home"]==-4.09 and P["resto"]["landing_intl_menos_home"]==0.12
    assert len(D["stadium_cells"])==10 and D["stadium_cells"][0]["stadium"]=="Tottenham Hotspur Stadium"
    assert D["pool_contrasts"][0]["final_sin_tott_menos_home"]==-3.41
    assert D["pool_contrasts"][1]["final_resto_menos_tottenham"]==-2.02
    print("OK test_nfl_punt_landing_international_stadium_pool_origin")
if __name__=="__main__": main()
