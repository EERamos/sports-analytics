#!/usr/bin/env python3
"""Tests pieza 382: caída intl designado x descanso x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_international_designated_rest_origin.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["intl_n"]==188 and m["intl_games"]==22
    assert m["intl_rest_counts"]=={"normal":180,"largo":8}
    assert m["intl_designated_rest_counts"]["0_corto"]==0 and m["intl_designated_rest_counts"]["1_bye"]==0
    assert m["counts"]["sin_partido_anterior_en_cache"]==752
    rc={(x["designated_away"],x["rest_bucket"]):x for x in D["rest_contrasts"]}
    assert rc[(0,"normal")]["final_intl_menos_home"]==-1.53 and rc[(0,"normal")]["n_intl"]==86
    assert rc[(1,"normal")]["final_intl_menos_home"]==-4.11 and rc[(1,"normal")]["n_intl"]==94
    assert rc[(0,"largo")]["n_intl"]==4 and rc[(1,"largo")]["n_intl"]==4
    did={x["rest_bucket"]:x for x in D["designated_did"]}
    assert did["normal"]["final_did"]==-2.58
    assert any(x["rest_bucket"]=="corto" and x["side"]==1 for x in m["rest_absent_cells"])
    assert any(x["rest_bucket"]=="bye" and x["side"]==1 for x in m["rest_absent_cells"])
    print("OK test_nfl_punt_landing_international_designated_rest_origin")
if __name__=="__main__": main()
