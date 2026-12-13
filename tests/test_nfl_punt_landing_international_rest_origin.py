#!/usr/bin/env python3
"""Tests pieza 338: caída internacional x descanso x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_international_rest_origin.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["intl_n"]==188 and m["intl_games"]==22
    assert m["intl_rest_counts"]=={"7":180,"8":8}
    assert m["counts"]["sin_partido_anterior_en_cache"]==752
    rc={x["rest_bucket"]:x for x in D["rest_contrasts"]}
    assert rc["normal"]["final_intl_menos_home"]==-2.88 and rc["normal"]["n_intl"]==180
    assert rc["largo"]["final_intl_menos_home"]==1.88 and rc["largo"]["n_intl"]==8
    assert "corto" not in rc and "bye" not in rc
    assert any(x["side"]==1 and x["rest_bucket"]=="corto" for x in m["rest_absent_cells"])
    assert D["did_total"][0]["final_did"]==4.76
    pin=[x for x in D["contrasts"] if x["rest_bucket"]=="normal" and x["origin"]=="pin"][0]
    assert pin["final_intl_menos_home"]==-6.48 and pin["n_intl"]==31
    print("OK test_nfl_punt_landing_international_rest_origin")
if __name__=="__main__": main()
