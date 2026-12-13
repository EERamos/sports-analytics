#!/usr/bin/env python3
"""Tests pieza 301: huella superficie x entrada rival (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_surface_opponent_entry.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["matches"]==27038 and D["meta"]["tourney_date_max"]=="20260525"
    assert D["meta"]["small_cells"]==1 and D["meta"]["absent_cells"]==[]
    assert D["meta"]["excluded"]["superficie_Carpet"]==18
    z={(x["surface"],x["cohort"]):x for x in D["cells"]}
    assert len(z)==12
    assert z[("Clay","WC")]["hold_pct_gap_vs_rival_directa_pp"]==4.95
    assert z[("Grass","WC")]["hold_pct_gap_vs_rival_directa_pp"]==0.67
    assert z[("Grass","LL")]["small_cell"] is True
    c={x["cohort"]:x for x in D["contrasts"]}
    assert c["WC"]["interaccion_hierba_menos_directa_pp"]==-2.88
    assert c["directa"]["hold_arcilla_menos_dura_pp"]==-4.22
    print("OK test_atp_style_fingerprint_surface_opponent_entry")
if __name__=="__main__": main()
