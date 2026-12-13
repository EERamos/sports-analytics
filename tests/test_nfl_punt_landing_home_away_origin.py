#!/usr/bin/env python3
"""Tests pieza 306: caída local/visitante x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_home_away_origin.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["punts_analyzed"]==10469 and D["meta"]["local_base_n"]==5113
    assert D["meta"]["small_cells"]==0 and len(D["cells"])==6
    assert sum(x["n"] for x in D["cells"])==10469
    c={x["origin"]:x for x in D["contrasts"]}
    assert c["pin"]["final_visitante_menos_local"]==-0.13
    assert c["medio"]["final_visitante_menos_local"]==-0.24
    assert c["bombazo"]["final_visitante_menos_local"]==0.99
    assert c["interaccion"]["final_visitante_menos_local"]==1.12
    nm={x["origin"]:x for x in D["no_morning_contrasts"]}
    assert nm["bombazo"]["final_visitante_menos_local"]==1.01
    print("OK test_nfl_punt_landing_home_away_origin")
if __name__=="__main__": main()
