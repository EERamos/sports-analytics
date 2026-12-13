#!/usr/bin/env python3
"""Tests pieza 417: huella entrada x cuadro x altura del rival (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_own_entry_draw_opp_height.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==25359 and m["tourney_date_max"]=="20260525"
    assert m["small_cells"]==12 and len(m["absent_cells"])==0 and len(D["cells"])==36
    assert m["opp_height_axis_counts"]=={"<186":24543,"186-190":9391,"191+":16013}
    oc={(x["own_entry"],x["draw_cohort"]):x for x in D["opp_height_contrasts"]}
    assert oc[("directa","le32")]["hold_gap_pp"]==2.95 and oc[("directa","le32")]["n"]==6177
    assert oc[("directa","96_128")]["hold_gap_pp"]==1.98
    assert oc[("directa","le32")]["return_gap_pp"]==-3.55
    c={(x["own_entry"],x["opp_height"]):x for x in D["contrasts"]}
    assert c[("Q","191+")]["hold_gap_96_128_pp"]==-4.15 and c[("Q","191+")]["n_96_128"]==540
    assert c[("Q","<186")]["hold_gap_96_128_pp"]==-4.45
    assert c[("Q","191+")]["interaccion_grande_menos_chico_pp"]==-1.77
    print("OK test_atp_style_own_entry_draw_opp_height")
if __name__=="__main__": main()
