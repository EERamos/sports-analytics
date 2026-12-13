#!/usr/bin/env python3
"""Tests pieza 358: internacional x temperatura x origen (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_international_temp_origin.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["intl_n"]==197 and m["intl_games"]==24
    assert m["intl_temp_band_counts"]=={"templado":78,"sin_temp":112,"fresco":7}
    absent={a["temp_band"] for a in m["absent_cells"] if a["side"]==1}
    assert absent=={"frio","calido"}
    c={x["temp_band"]:x for x in D["temp_band_contrasts"]}
    assert c["templado"]["final_intl_menos_home"]==-1.66 and c["templado"]["n_intl"]==78
    assert c["fresco"]["final_intl_menos_home"]==-3.76 and c["fresco"]["games_intl"]==1
    assert c["sin_temp"]["final_intl_menos_home"]==-3.1 and c["sin_temp"]["n_intl"]==112
    did={x["temp_band"]:x for x in D["did_total"]}
    assert did["fresco"]["final_did"]==-2.1 and did["sin_temp"]["final_did"]==-1.44
    print("OK test_nfl_punt_landing_international_temp_origin")
if __name__=="__main__": main()
