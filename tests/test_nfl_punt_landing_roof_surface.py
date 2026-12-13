#!/usr/bin/env python3
"""Tests pieza 258: caída techo x superficie (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_roof_surface.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["pbp_columns"]==372 and D["meta"]["stadium_field_present"] is True
    assert D["meta"]["punts_analyzed"]==11944 and D["meta"]["stadiums"]==45
    assert D["meta"]["roof_counts"]["outdoors"]==8091
    assert len(D["cells"])==12 and len(D["stadiums"])==45
    assert D["interaction"]["final_resid_interaction"]==-1.02
    assert D["interaction"]["landing_resid_interaction"]==1.21
    closed=[x for x in D["contrasts"] if x["roof"]=="closed"][0]
    assert closed["final_resid_artificial_menos_grass"]==-2.17
    print("OK test_nfl_punt_landing_roof_surface")
if __name__=="__main__": main()
