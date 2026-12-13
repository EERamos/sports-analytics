#!/usr/bin/env python3
"""Tests pieza 314: caída neutral internacional proxy x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_international_neutral_origin.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["punts_analyzed"]==10469 and m["intl_n"]==197 and m["intl_games"]==24
    assert m["domestica_n"]==11 and m["domestica_games"]==2 and m["neutral_games_total"]==26
    assert m["morning_intl_n"]==180 and m["morning_intl_games"]==21 and m["small_cells"]==6
    c={(x["side"],x["origin"]):x for x in D["cells"]}
    assert len(c)==9 and sum(x["n"] for x in c.values())==10469
    assert c[(1,"pin")]["n"]==34 and c[(1,"pin")]["final_resid"]==-7.58
    con={x["origin"]:x for x in D["contrasts"]}
    assert con["pin"]["final_intl_menos_home"]==-7.45
    assert con["medio"]["final_intl_menos_home"]==-1.16
    assert con["bombazo"]["final_intl_menos_home"]==-2.67
    assert con["interaccion"]["final_intl_menos_home"]==4.78
    assert all(x["side"]!=1 for x in D["post_cells"])
    assert len(D["stadium_rows"])==12
    print("OK test_nfl_punt_landing_international_neutral_origin")
if __name__=="__main__": main()
