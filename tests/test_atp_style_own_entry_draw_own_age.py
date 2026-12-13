#!/usr/bin/env python3
"""Tests pieza 409: huella entrada x cuadro x edad propia (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_own_entry_draw_own_age.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==25462 and m["tourney_date_max"]=="20260525"
    assert m["small_cells"]==12 and m["absent_cells"]==[] and m["cells_total"]==36
    assert len(D["cells"])==36
    c={(x["own_entry"],x["draw_cohort"],x["own_age"]):x for x in D["cells"]}
    assert c[("directa","le32","30+")]["hold_gap_vs_menos25_pp"]==-1.38
    assert c[("directa","96_128","30+")]["hold_gap_vs_menos25_pp"]==-0.79
    assert c[("Q","96_128","30+")]["hold_pct_gap_vs_propia_directa_pp"]==-5.85
    assert c[("Q","96_128","30+")]["player_matches"]==252
    assert c[("Q","96_128","<25")]["hold_pct_gap_vs_propia_directa_pp"]==-4.9
    q=[x for x in D["contrasts"] if x["own_entry"]=="Q" and x["own_age"]=="30+"][0]
    assert q["interaccion_grande_menos_chico_pp"]==-3.87
    print("OK test_atp_style_own_entry_draw_own_age")
if __name__=="__main__": main()
