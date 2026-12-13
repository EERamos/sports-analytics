#!/usr/bin/env python3
"""Tests pieza 330: caída internacional x designado x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_international_designated_origin.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["intl_n"]==197 and m["intl_games"]==24
    T={(c["side"],c["designated_away"]):c for c in D["designated_totals"]}
    assert T[(1,0)]["n"]==94 and T[(1,1)]["n"]==103
    assert T[(1,0)]["n"]+T[(1,1)]["n"]==197
    C={c["origin"]:c for c in D["designated_contrasts"]}
    assert C["total"]["final_intl_local_menos_home_local"]==-1.92
    assert C["total"]["final_intl_visitante_menos_home_visitante"]==-3.65
    assert C["total"]["did_visitante_menos_local"]==-1.73
    assert C["total"]["landing_did_visitante_menos_local"]==-0.26
    assert C["pin"]["did_visitante_menos_local"]==-2.44
    assert C["medio"]["did_visitante_menos_local"]==-1.65
    assert C["bombazo"]["did_visitante_menos_local"]==-1.71
    intl=[c for c in D["designated_cells"] if c["side"]==1]
    assert len(intl)==6 and all(c["small_cell"] for c in intl)
    print("OK test_nfl_punt_landing_international_designated_origin")
if __name__=="__main__": main()
