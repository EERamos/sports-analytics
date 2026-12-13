#!/usr/bin/env python3
"""Tests pieza 377: huella entrada x nivel x edad rival (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_own_entry_level_opponent_age.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==25462 and m["tourney_date_max"]=="20260525"
    assert m["cells_total"]==36 and m["small_cells"]==11 and m["absent_cells"]==[]
    assert len(D["cells"])==36
    c={(x["own_entry"],x["level"],x["opp_age"]):x for x in D["cells"]}
    assert c[("Q","G","30+")]["hold_pct_gap_vs_propia_directa_pp"]==-6.5
    assert c[("Q","G","30+")]["player_matches"]==232
    assert c[("Q","G","<25")]["hold_pct_gap_vs_propia_directa_pp"]==-3.36
    assert c[("WC","G","30+")]["hold_pct_gap_vs_propia_directa_pp"]==-5.34 and c[("WC","G","30+")]["small_cell"]
    assert c[("Q","A","30+")]["hold_pct_gap_vs_propia_directa_pp"]==-3.61
    con={(x["own_entry"],x["level"]):x for x in D["contrasts"]}
    assert con[("Q","G")]["interaccion_rival_30mas_menos_menor25_pp"]==-3.14
    assert con[("Q","A")]["interaccion_rival_30mas_menos_menor25_pp"]==-0.55
    assert D["correlations"][0]["r"]==0.746
    print("OK test_atp_style_own_entry_level_opponent_age")
if __name__=="__main__": main()
