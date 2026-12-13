#!/usr/bin/env python3
"""Tests pieza 350: internacional x clima-texto x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_international_weather_text_origin.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["intl_n"]==197 and m["intl_games"]==24
    assert m["intl_weather_text_counts"]=={"seco":154,"lluvia":31,"sin_condicion":12}
    absent={a["weather_text"] for a in m["absent_cells"] if a["side"]==1}
    assert absent=={"nieve","niebla","amenaza"}
    c={x["weather_text"]:x for x in D["weather_text_contrasts"]}
    assert c["lluvia"]["final_intl_menos_home"]==-3.07 and c["lluvia"]["n_intl"]==31
    assert c["seco"]["final_intl_menos_home"]==-2.81 and c["seco"]["games_intl"]==18
    did={x["weather_text"]:x for x in D["did_total"]}
    assert did["lluvia"]["final_did"]==-0.26 and did["lluvia"]["landing_did"]==0.83
    print("OK test_nfl_punt_landing_international_weather_text_origin")
if __name__=="__main__": main()
