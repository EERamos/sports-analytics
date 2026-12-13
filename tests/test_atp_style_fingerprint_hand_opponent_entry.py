#!/usr/bin/env python3
"""Tests pieza 329: huella mano propia x entrada rival (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_hand_opponent_entry.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==27055 and m["small_cells"]==1 and m["absent_cells"]==[]
    assert m["excluded"]["sin_mano"]==299
    assert m["hand_cohort_counts"]=={"diestro":45692,"zurdo":7324}
    C={(c["hand_cohort"],c["cohort"]):c for c in D["cells"]}
    assert len(C)==8
    assert C[("zurdo","WC")]["hold_pct_gap_vs_rival_directa_pp"]==3.01
    assert C[("diestro","WC")]["hold_pct_gap_vs_rival_directa_pp"]==3.59
    assert C[("zurdo","Q")]["hold_pct_gap_vs_rival_directa_pp"]==2.21
    assert C[("diestro","Q")]["hold_pct_gap_vs_rival_directa_pp"]==2.35
    assert C[("zurdo","LL")]["small_cell"] and C[("zurdo","LL")]["player_matches"]==181
    wc=[c for c in D["contrasts"] if c["cohort"]=="WC"][0]
    assert wc["interaccion_zurdo_menos_directa_pp"]==-0.58
    print("OK test_atp_style_fingerprint_hand_opponent_entry")
if __name__=="__main__": main()
