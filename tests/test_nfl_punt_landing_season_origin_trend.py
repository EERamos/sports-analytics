#!/usr/bin/env python3
"""Tests pieza 274: caída año x origen tendencia (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_landing_season_origin_trend.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["punts_analyzed"]==11944
    assert D["meta"]["year_counts"]=={"2021":2066,"2022":2188,"2023":2257,"2024":2034,"2025":1924,"2026":1475}
    assert len(D["cells"])==18 and D["meta"]["absent_cells"]==[]
    k={x["origin"]:x for x in D["contrasts"]}
    assert k["bombazo"]["landing_slope_yd_por_ano"]==-0.33
    assert k["bombazo"]["final_slope_sin_2026_yd_por_ano"]==-0.015
    assert k["medio"]["touchback_resid_gap_2025_2021_pp"]==1.79
    assert k["pin"]["inside10_resid_gap_2025_2021_pp"]==-6.23
    assert D["interaction"]["final_2025_2021_interaction"]==-0.93
    assert D["interaction"]["final_slope_sin_2026_interaction"]==-0.043
    print("OK test_nfl_punt_landing_season_origin_trend")
if __name__=="__main__": main()
