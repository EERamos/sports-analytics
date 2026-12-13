#!/usr/bin/env python3
"""Tests pieza 313: huella cuadro x entrada del rival (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_draw_opponent_entry.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["matches"]==27055 and D["meta"]["small_cells"]==0
    assert len(D["meta"]["absent_cells"])==3
    assert D["meta"]["draw_pool_counts"]=={"24_32":13157,"96_128":7893,"le16":1676,"48_64":4329}
    c={(x["draw_pool"],x["cohort"]):x for x in D["cells"]}
    assert len(c)==13
    assert c[("24_32","Q")]["hold_pct_gap_vs_rival_directa_pp"]==1.62
    assert c[("48_64","Q")]["hold_pct_gap_vs_rival_directa_pp"]==3.21
    assert c[("96_128","Q")]["hold_pct_gap_vs_rival_directa_pp"]==2.91
    assert c[("24_32","WC")]["hold_pct_gap_vs_rival_directa_pp"]==3.44
    assert c[("96_128","WC")]["hold_pct_gap_vs_rival_directa_pp"]==3.43
    assert c[("96_128","LL")]["hold_pct_gap_vs_rival_directa_pp"]==3.72
    con={x["cohort"]:x for x in D["contrasts"]}
    assert con["Q"]["interaccion_grande_menos_directa_pp"]==1.29
    assert con["WC"]["interaccion_grande_menos_directa_pp"]==-0.01
    print("OK test_atp_style_fingerprint_draw_opponent_entry")
if __name__=="__main__": main()
