#!/usr/bin/env python3
"""Tests pieza 318: caída internacional mañana x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_international_morning_origin.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["punts_analyzed"]==10469 and m["pbp_columns"]==372
    assert m["intl_manana_n"]==180 and m["intl_manana_games"]==21
    assert m["intl_resto_n"]==17 and m["intl_resto_games"]==3 and m["domestica_n"]==11
    assert m["small_cells"]==9
    C={(c["side"],c["origin"]):c for c in D["cells"]}
    assert C[(1,"pin")]["n"]==31 and C[(1,"pin")]["small_cell"] is True
    assert C[(2,"pin")]["n"]==3
    k={c["origin"]:c for c in D["contrasts"]}
    assert k["pin"]["final_manana_menos_home"]==-6.67 and k["pin"]["n_manana"]==31
    assert k["medio"]["final_manana_menos_home"]==-1.33
    assert k["bombazo"]["final_manana_menos_home"]==-2.78
    assert k["bombazo"]["landing_manana_menos_home"]==-2.14
    assert k["interaccion"]["final_manana_menos_home"]==3.89
    assert sum(c["n"] for c in D["cells"])==10469
    print("OK test_nfl_punt_landing_international_morning_origin")
if __name__=="__main__": main()
