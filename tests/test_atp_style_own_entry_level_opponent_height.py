#!/usr/bin/env python3
"""Tests pieza 381: huella entrada x nivel x altura rival (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_own_entry_level_opponent_height.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==25462 and m["tourney_date_max"]=="20260525"
    assert m["cells_total"]==36 and m["small_cells"]==13 and m["absent_cells"]==[]
    assert m["excluded"]["sin_altura_rival"]==103
    assert len(D["cells"])==36
    c={(x["own_entry"],x["level"],x["opp_height"]):x for x in D["cells"]}
    assert c[("Q","G","<186")]["hold_pct_gap_vs_propia_directa_pp"]==-5.3
    assert c[("Q","G","<186")]["player_matches"]==405
    assert c[("Q","G","191+")]["hold_pct_gap_vs_propia_directa_pp"]==-4.13
    assert c[("LL","G","<186")]["hold_pct_gap_vs_propia_directa_pp"]==-7.18 and c[("LL","G","<186")]["small_cell"]
    assert c[("Q","A","191+")]["hold_pct_gap_vs_propia_directa_pp"]==-2.59
    con={(x["own_entry"],x["level"]):x for x in D["contrasts"]}
    assert con[("Q","G")]["interaccion_rival_191mas_menos_menor186_pp"]==1.17
    assert all(x["interaccion_rival_191mas_menos_menor186_pp"]>0 for x in D["contrasts"])
    assert D["correlations"][0]["r"]==0.542
    print("OK test_atp_style_own_entry_level_opponent_height")
if __name__=="__main__": main()
