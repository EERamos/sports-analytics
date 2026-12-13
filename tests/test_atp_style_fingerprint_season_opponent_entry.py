#!/usr/bin/env python3
"""Tests pieza 317: huella temporada x entrada del rival (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_season_opponent_entry.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==27055 and m["tourney_date_max"]=="20260525"
    assert m["season_pool_counts"]=={"ene_mar":8873,"abr_jun":7293,"jul_sep":7336,"oct_dic":3553}
    assert m["small_cells"]==1 and m["absent_cells"]==[]
    C={(c["season_pool"],c["cohort"]):c for c in D["cells"]}
    assert len(C)==16
    assert C[("ene_mar","Q")]["hold_pct_gap_vs_rival_directa_pp"]==1.81
    assert C[("abr_jun","Q")]["hold_pct_gap_vs_rival_directa_pp"]==3.01
    assert C[("oct_dic","WC")]["hold_pct_gap_vs_rival_directa_pp"]==1.96
    assert C[("oct_dic","LL")]["small_cell"] is True and C[("oct_dic","LL")]["player_matches"]==167
    q=[c for c in D["contrasts"] if c["cohort"]=="Q"][0]
    assert q["interaccion_abr_jun_menos_directa_pp"]==1.2
    wc=[c for c in D["contrasts"] if c["cohort"]=="WC"][0]
    assert wc["interaccion_oct_dic_menos_directa_pp"]==-1.69
    assert sum(c["player_matches"] for c in D["cells"])==53315
    print("OK test_atp_style_fingerprint_season_opponent_entry")
if __name__=="__main__": main()
