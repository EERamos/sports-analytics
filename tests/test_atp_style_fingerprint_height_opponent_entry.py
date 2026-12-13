#!/usr/bin/env python3
"""Tests pieza 325: huella altura propia x entrada rival (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_height_opponent_entry.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==27055 and m["small_cells"]==3 and m["absent_cells"]==[]
    assert m["excluded"]["sin_altura_propia"]==419
    assert m["height_cohort_counts"]["lt180"]==5122 and m["height_cohort_counts"]["196p"]==8263
    C={(c["height_cohort"],c["cohort"]):c for c in D["cells"]}
    assert len(C)==20
    assert C[("lt180","WC")]["hold_pct_gap_vs_rival_directa_pp"]==4.78
    assert C[("196p","WC")]["hold_pct_gap_vs_rival_directa_pp"]==3.03
    assert C[("lt180","Q")]["hold_pct_gap_vs_rival_directa_pp"]==2.92
    assert C[("196p","Q")]["hold_pct_gap_vs_rival_directa_pp"]==1.99
    assert C[("lt180","LL")]["small_cell"] and C[("196p","LL")]["small_cell"]
    wc=[c for c in D["contrasts"] if c["cohort"]=="WC"][0]
    assert wc["interaccion_196p_menos_directa_pp"]==-1.75
    print("OK test_atp_style_fingerprint_height_opponent_entry")
if __name__=="__main__": main()
