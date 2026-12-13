#!/usr/bin/env python3
"""Tests pieza 370: intl x designado x temperatura x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_international_designated_temp_origin.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["intl_n"]==197 and m["intl_games"]==24
    assert m["intl_temp_band_counts"]=={"templado":78,"sin_temp":112,"fresco":7}
    assert m["intl_designated_temp_counts"]["1_sin_temp"]==56
    assert m["intl_designated_temp_counts"]["0_frio"]==0 and m["intl_designated_temp_counts"]["1_calido"]==0
    C={(c["designated_away"],c["temp_band"]):c for c in D["temp_band_contrasts"]}
    assert C[(1,"templado")]["final_intl_menos_home"]==-1.07 and C[(1,"templado")]["n_intl"]==41
    assert C[(0,"templado")]["final_intl_menos_home"]==-2.31 and C[(0,"templado")]["games_intl"]==9
    assert C[(1,"sin_temp")]["final_intl_menos_home"]==-4.97 and C[(0,"sin_temp")]["final_intl_menos_home"]==-1.24
    assert C[(1,"fresco")]["n_intl"]==6 and C[(0,"fresco")]["n_intl"]==1
    did={c["temp_band"]:c for c in D["designated_did"]}
    assert did["templado"]["final_did"]==1.24 and did["sin_temp"]["final_did"]==-3.73
    assert did["fresco"]["games_local"]==1
    print("OK test_nfl_punt_landing_international_designated_temp_origin")
if __name__=="__main__": main()
