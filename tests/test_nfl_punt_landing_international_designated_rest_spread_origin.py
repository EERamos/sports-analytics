#!/usr/bin/env python3
"""Tests pieza 418: intl designado x descanso x spread (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_international_designated_rest_spread_origin.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["intl_n"]==188 and m["intl_games"]==22
    assert m["intl_rest_spread_counts"]=={"normal_nofav":62,"normal_parejo":74,"normal_fav":44,"largo_nofav":4,"largo_fav":4}
    assert m["intl_small_cells"]==22
    dd={x["rest_bucket"]:x for x in D["designated_did"]}
    assert set(dd)=={"normal_nofav","normal_parejo","normal_fav"}
    assert dd["normal_parejo"]["final_did"]==-6.54
    assert dd["normal_parejo"]["n_intl_local"]==33 and dd["normal_parejo"]["n_intl_visitante"]==41
    assert dd["normal_nofav"]["final_did"]==-2.12 and dd["normal_fav"]["final_did"]==4.35
    ti={x["spread_band"]:x for x in D["spread_interaction"]}
    assert ti["fav"]["final_did"]==6.47 and ti["parejo"]["final_did"]==-4.42
    print("OK test_nfl_punt_landing_international_designated_rest_spread_origin")
if __name__=="__main__": main()
