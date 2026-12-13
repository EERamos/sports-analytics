#!/usr/bin/env python3
"""Tests pieza 341: huella entrada propia x superficie x rival (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_own_entry_surface_opponent_entry.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==27038 and m["tourney_date_max"]=="20260525"
    assert m["cells_total"]==48 and m["small_cells"]==28 and m["absent_cells"]==[]
    assert sum(c["player_matches"] for c in D["cells"])==52494
    c={(x["own_entry"],x["surface"],x["opp_entry"]):x for x in D["cells"]}
    assert c[("directa","Clay","WC")]["hold_pct_gap_vs_rival_directa_pp"]==4.79
    assert c[("directa","Grass","WC")]["hold_pct_gap_vs_rival_directa_pp"]==1.05
    assert c[("directa","Hard","Q")]["hold_pct_gap_vs_rival_directa_pp"]==2.73
    con={(x["own_entry"],x["opp_entry"]):x for x in D["contrasts"]}
    assert con[("directa","WC")]["interaccion_hierba_menos_dura_pp"]==-2.69
    own={(x["own_entry"],x["surface"]):x for x in D["own_contrasts"]}
    assert own[("LL","Hard")]["hold_gap_pp"]==-5.68
    assert D["correlations"][0]["r"]==0.824
    print("OK test_atp_style_own_entry_surface_opponent_entry")
if __name__=="__main__": main()
