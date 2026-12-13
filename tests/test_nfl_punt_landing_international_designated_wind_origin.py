#!/usr/bin/env python3
"""Tests pieza 366: intl x designado x viento x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_international_designated_wind_origin.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["intl_n"]==197 and m["intl_games"]==24
    assert m["intl_wind_band_counts"]=={"leve":45,"moderado":27,"sin_viento":112,"calma":13}
    assert m["intl_designated_wind_counts"]["1_sin_viento"]==56
    assert m["intl_designated_wind_counts"]["0_fuerte"]==0 and m["intl_designated_wind_counts"]["1_fuerte"]==0
    C={(c["designated_away"],c["wind_band"]):c for c in D["wind_band_contrasts"]}
    assert C[(1,"sin_viento")]["final_intl_menos_home"]==-4.97 and C[(1,"sin_viento")]["n_intl"]==56
    assert C[(0,"sin_viento")]["final_intl_menos_home"]==-1.24
    assert C[(1,"leve")]["final_intl_menos_home"]==-0.37 and C[(0,"leve")]["final_intl_menos_home"]==-2.21
    assert C[(1,"moderado")]["final_intl_menos_home"]==2.05 and C[(1,"moderado")]["games_intl"]==3
    did={c["wind_band"]:c for c in D["designated_did"]}
    assert did["sin_viento"]["final_did"]==-3.73 and did["leve"]["final_did"]==1.84
    assert did["moderado"]["final_did"]==5.29 and did["calma"]["n_intl_local"]==3
    print("OK test_nfl_punt_landing_international_designated_wind_origin")
if __name__=="__main__": main()
