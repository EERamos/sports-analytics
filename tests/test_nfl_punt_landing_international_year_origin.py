#!/usr/bin/env python3
"""Tests pieza 322: caída internacional x año (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_international_year_origin.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["punts_analyzed"]==10469 and m["pbp_columns"]==372
    assert m["intl_n"]==197 and m["intl_games"]==24 and m["domestica_n"]==11
    assert m["small_cells"]==6 and m["year_small_cells"]==5 and m["year_origin_small_cells"]==15
    y={c["year"]:c for c in D["year_trend"]}
    assert y[2021]["n"]==14 and y[2021]["final_intl_menos_home"]==0.09
    assert y[2022]["final_intl_menos_home"]==-3.92 and y[2025]["final_intl_menos_home"]==-2.24
    assert sum(c["n"] for c in D["year_trend"])==197
    t=D["trend"]
    assert t["final_intl_menos_home"]["slope_weighted_per_year"]==0.003
    assert t["final_intl_menos_home"]["slope_per_year"]==-0.432
    assert t["tardio_menos_temprano_final"]==0.18
    p={c["pool"]:c for c in D["pools"]}
    assert p["Temprano 2021–22"]["final_intl_menos_home"]==-2.89
    assert p["Tardío 2024–25"]["final_intl_menos_home"]==-2.71
    k={c["origin"]:c for c in D["contrasts"]}
    assert k["pin"]["final_intl_menos_home"]==-7.45 and k["pin"]["n_intl"]==34
    assert k["bombazo"]["final_intl_menos_home"]==-2.67
    assert sum(c["n"] for c in D["cells"])==10469
    print("OK test_nfl_punt_landing_international_year_origin")
if __name__=="__main__": main()
