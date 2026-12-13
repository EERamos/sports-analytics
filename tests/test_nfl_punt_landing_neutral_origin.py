#!/usr/bin/env python3
"""Tests pieza 310: caída sede neutral x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_neutral_origin.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["punts_analyzed"]==10469 and D["meta"]["neutral_n"]==208
    assert D["meta"]["neutral_games"]==26 and D["meta"]["small_cells"]==3
    assert D["meta"]["expected_fallback_counts"]=={}
    c={(x["neutral"],x["origin"]):x for x in D["cells"]}
    assert c[(1,"pin")]["n"]==37 and c[(1,"pin")]["final_resid"]==-7.61
    assert c[(1,"medio")]["n"]==91 and c[(1,"bombazo")]["n"]==80
    assert all(c[(1,o)]["small_cell"] for o in ("pin","medio","bombazo"))
    k={x["origin"]:x for x in D["contrasts"]}
    assert k["pin"]["final_neutral_menos_home"]==-7.48
    assert k["medio"]["final_neutral_menos_home"]==-1.32
    assert k["bombazo"]["final_neutral_menos_home"]==-2.3
    assert k["bombazo"]["landing_neutral_menos_home"]==-1.82
    print("OK test_nfl_punt_landing_neutral_origin")
if __name__=="__main__": main()
