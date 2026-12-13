#!/usr/bin/env python3
"""Tests pieza 302: caída ventana de inicio x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_start_window_origin.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["pbp_columns"]==372
    assert D["meta"]["travel_timezone_coord_columns_found"]==[]
    assert D["meta"]["punts_analyzed"]==10469 and D["meta"]["small_cells"]==3
    assert D["meta"]["start_time_missing_punts"]==0
    z={(x["slot"],x["origin"]):x for x in D["cells"]}
    assert len(z)==12 and sum(x["n"] for x in z.values())==10469
    assert z[("manana","pin")]["n"]==37 and z[("manana","pin")]["small_cell"] is True
    c={x["slot"]:x for x in D["contrasts"]}
    assert c["manana"]["final_pin"]==-5.94 and c["tardia"]["final_pin"]==3.67
    assert c["tardia"]["final_interaction_bombazo_menos_pin"]==-4.23
    print("OK test_nfl_punt_landing_start_window_origin")
if __name__=="__main__": main()
