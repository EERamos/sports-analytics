#!/usr/bin/env python3
"""Tests pieza 254: caída superficie x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_surface_origin.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["pbp_columns"]==372 and D["meta"]["surface_field_present"] is True
    assert D["meta"]["punts_analyzed"]==11944
    assert D["meta"]["surface_counts"]["grass"]==5802
    assert D["meta"]["surface_counts"]["(vacío)"]==1328
    pin=D["contrasts"][0]
    assert pin["final_resid_artificial_menos_grass"]==-2.47
    assert pin["touchback_resid_gap_pp"]==-4.07
    assert pin["aire_libre_final_artificial_menos_grass"]==-1.34
    assert D["missing_by_year"][-1]["sin_dato_pct"]==0.6658
    print("OK test_nfl_punt_landing_surface_origin")
if __name__=="__main__": main()
