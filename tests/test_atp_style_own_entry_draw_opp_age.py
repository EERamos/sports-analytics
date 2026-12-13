#!/usr/bin/env python3
"""Tests pieza 413: huella entrada x cuadro x edad del rival (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_own_entry_draw_opp_age.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==25462 and m["tourney_date_max"]=="20260525"
    assert m["small_cells"]==12 and len(m["absent_cells"])==0 and len(D["cells"])==36
    assert m["opp_age_axis_counts"]=={"25-29":20130,"30+":13667,"<25":16353}
    oc={(x["own_entry"],x["draw_cohort"]):x for x in D["opp_age_contrasts"]}
    assert oc[("directa","le32")]["hold_gap_pp"]==0.98 and oc[("directa","le32")]["n"]==5499
    assert oc[("directa","96_128")]["hold_gap_pp"]==0.74
    assert oc[("Q","96_128")]["hold_gap_pp"]==-1.49
    c={(x["own_entry"],x["opp_age"]):x for x in D["contrasts"]}
    assert c[("Q","30+")]["hold_gap_96_128_pp"]==-5.43 and c[("Q","30+")]["n_96_128"]==377
    assert c[("Q","<25")]["hold_gap_96_128_pp"]==-3.2
    assert c[("Q","30+")]["interaccion_grande_menos_chico_pp"]==-1.93
    print("OK test_atp_style_own_entry_draw_opp_age")
if __name__=="__main__": main()
