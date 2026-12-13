#!/usr/bin/env python3
"""Tests pieza 385: huella entrada x nivel x edad propia (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_own_entry_level_own_age.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==25462 and m["tourney_date_max"]=="20260525"
    assert m["cells_total"]==36 and m["small_cells"]==12 and m["absent_cells"]==[]
    assert len(D["cells"])==36
    c={(x["own_entry"],x["level"],x["own_age"]):x for x in D["cells"]}
    assert c[("WC","A","<25")]["hold_pct_gap_vs_propia_directa_pp"]==-6.04
    assert c[("WC","A","<25")]["player_matches"]==1040
    assert c[("WC","A","30+")]["hold_pct_gap_vs_propia_directa_pp"]==-2.62
    assert c[("Q","G","<25")]["hold_pct_gap_vs_propia_directa_pp"]==-5.44
    assert c[("Q","G","30+")]["hold_pct_gap_vs_propia_directa_pp"]==-6.03 and c[("Q","G","30+")]["small_cell"]
    con={(x["own_entry"],x["level"]):x for x in D["contrasts"]}
    assert con[("WC","A")]["interaccion_30mas_menos_menor25_pp"]==3.42
    assert con[("Q","G")]["interaccion_30mas_menos_menor25_pp"]==-0.59
    assert all(con[("WC",lv)]["interaccion_30mas_menos_menor25_pp"]>0 for lv in ("G","M","A"))
    assert D["correlations"][0]["r"]==0.794
    print("OK test_atp_style_own_entry_level_own_age")
if __name__=="__main__": main()
