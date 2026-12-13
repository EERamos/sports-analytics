#!/usr/bin/env python3
"""Tests pieza 362: intl x designado x clima x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_international_designated_weather_origin.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["intl_n"]==197 and m["intl_games"]==24
    assert m["intl_designated_weather_counts"]["1_lluvia"]==16
    assert m["intl_designated_weather_counts"]["0_lluvia"]==15
    assert m["intl_designated_weather_counts"]["0_nieve"]==0
    assert m["intl_designated_weather_counts"]["1_niebla"]==0
    rc={(c["designated_away"],c["weather_text"]):c for c in D["weather_text_contrasts"]}
    assert rc[(1,"lluvia")]["final_intl_menos_home"]==-5.63
    assert rc[(0,"lluvia")]["final_intl_menos_home"]==-0.36
    assert rc[(1,"seco")]["final_intl_menos_home"]==-3.53
    assert rc[(0,"seco")]["final_intl_menos_home"]==-2.01
    dd={c["weather_text"]:c for c in D["designated_did"]}
    assert dd["lluvia"]["final_did"]==-5.27 and dd["seco"]["final_did"]==-1.52
    print("OK test_nfl_punt_landing_international_designated_weather_origin")
if __name__=="__main__": main()
