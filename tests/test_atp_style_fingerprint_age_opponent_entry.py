#!/usr/bin/env python3
"""Tests pieza 321: huella edad propia x entrada del rival (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_age_opponent_entry.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==27055 and m["tourney_date_max"]=="20260525"
    assert m["age_cohort_counts"]=={"25_28":17389,"29_32":11611,"33p":6459,"21_24":13517,"lt21":4337}
    assert m["small_cells"]==2 and m["absent_cells"]==[]
    C={(c["age_cohort"],c["cohort"]):c for c in D["cells"]}
    assert len(C)==20
    assert C[("lt21","Q")]["hold_pct_gap_vs_rival_directa_pp"]==2.06
    assert C[("25_28","Q")]["hold_pct_gap_vs_rival_directa_pp"]==2.52
    assert C[("33p","Q")]["hold_pct_gap_vs_rival_directa_pp"]==2.22
    assert C[("lt21","WC")]["hold_pct_gap_vs_rival_directa_pp"]==4.22
    assert C[("29_32","WC")]["hold_pct_gap_vs_rival_directa_pp"]==2.76
    assert C[("lt21","LL")]["small_cell"] is True and C[("lt21","LL")]["player_matches"]==88
    assert C[("33p","LL")]["small_cell"] is True and C[("33p","LL")]["player_matches"]==159
    q=[c for c in D["contrasts"] if c["cohort"]=="Q"][0]
    assert q["interaccion_33p_menos_directa_pp"]==0.16
    wc=[c for c in D["contrasts"] if c["cohort"]=="WC"][0]
    assert wc["interaccion_29_32_menos_directa_pp"]==-1.46
    assert sum(c["player_matches"] for c in D["cells"])==53313
    print("OK test_atp_style_fingerprint_age_opponent_entry")
if __name__=="__main__": main()
