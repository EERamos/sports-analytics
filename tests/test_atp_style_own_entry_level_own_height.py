#!/usr/bin/env python3
"""Tests pieza 389: huella entrada x nivel x altura propia (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_own_entry_level_own_height.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==25462 and m["tourney_date_max"]=="20260525"
    assert m["cells_total"]==36 and m["small_cells"]==14 and m["absent_cells"]==[]
    assert len(D["cells"])==36
    c={(x["own_entry"],x["level"],x["own_height"]):x for x in D["cells"]}
    assert c[("Q","M","<186")]["hold_pct_gap_vs_propia_directa_pp"]==-0.81
    assert c[("Q","M","<186")]["player_matches"]==719
    assert c[("Q","M","191+")]["hold_pct_gap_vs_propia_directa_pp"]==-3.56
    assert c[("Q","G","<186")]["hold_pct_gap_vs_propia_directa_pp"]==-3.7
    assert c[("Q","G","191+")]["hold_pct_gap_vs_propia_directa_pp"]==-5.13
    assert c[("WC","A","<186")]["hold_pct_gap_vs_propia_directa_pp"]==-3.18
    assert c[("WC","A","191+")]["hold_pct_gap_vs_propia_directa_pp"]==-3.67
    con={(x["own_entry"],x["level"]):x for x in D["contrasts"]}
    assert con[("Q","M")]["interaccion_191mas_menos_menor186_pp"]==-2.75
    assert all(con[("Q",lv)]["interaccion_191mas_menos_menor186_pp"]<0 for lv in ("G","M","A"))
    assert D["correlations"][0]["r"]==0.824
    print("OK test_atp_style_own_entry_level_own_height")
if __name__=="__main__": main()
