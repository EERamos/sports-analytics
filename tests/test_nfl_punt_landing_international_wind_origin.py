#!/usr/bin/env python3
"""Tests pieza 354: internacional x viento x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_international_wind_origin.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["intl_n"]==197 and m["intl_games"]==24
    assert m["intl_wind_band_counts"]=={"leve":45,"moderado":27,"sin_viento":112,"calma":13}
    absent={a["wind_band"] for a in m["absent_cells"] if a["side"]==1}
    assert absent=={"fuerte"}
    c={x["wind_band"]:x for x in D["wind_band_contrasts"]}
    assert c["leve"]["final_intl_menos_home"]==-1.23 and c["leve"]["n_intl"]==45
    assert c["moderado"]["final_intl_menos_home"]==-0.62 and c["sin_viento"]["n_intl"]==112
    assert c["calma"]["final_intl_menos_home"]==-6.33 and c["calma"]["games_intl"]==2
    did={x["wind_band"]:x for x in D["did_total"]}
    assert did["leve"]["final_did"]==5.1 and did["moderado"]["final_did"]==5.71
    print("OK test_nfl_punt_landing_international_wind_origin")
if __name__=="__main__": main()
