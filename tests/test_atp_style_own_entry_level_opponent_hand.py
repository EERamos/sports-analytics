#!/usr/bin/env python3
"""Tests pieza 373: huella entrada x nivel x mano rival (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_own_entry_level_opponent_hand.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==25462 and m["tourney_date_max"]=="20260525"
    assert m["small_cells"]==8 and m["absent_cells"]==[] and m["cells_total"]==24
    assert m["excluded"]["mano_rival_desconocida"]==70
    c={(x["own_entry"],x["level"]):x for x in D["contrasts"]}
    assert c[("WC","A")]["hold_gap_L_pp"]==-5.37 and c[("WC","A")]["hold_gap_R_pp"]==-3.51
    assert c[("WC","A")]["interaccion_rival_zurdo_menos_diestro_pp"]==-1.86
    assert c[("Q","G")]["hold_gap_L_pp"]==-5.86 and c[("Q","G")]["n_L"]==119 and c[("Q","G")]["small_L"]
    assert c[("Q","A")]["interaccion_rival_zurdo_menos_diestro_pp"]==0.54
    assert c[("LL","M")]["interaccion_rival_zurdo_menos_diestro_pp"]==7.76 and c[("LL","M")]["n_L"]==29
    assert D["correlations"][0]["r"]==0.726
    print("OK test_atp_style_own_entry_level_opponent_hand")
if __name__=="__main__": main()
