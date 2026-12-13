#!/usr/bin/env python3
"""Tests pieza 347: entropía triple entrada x bases x marcador BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_inning_exact_base_score.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123869 and m["cells_total"]==150 and m["small_cells"]==69
    assert len(m["absent_cells"])==2 and len(D["cells"])==148
    assert sum(x["bip"] for x in D["cells"])==123869
    c0=D["contrasts"][0]
    assert c0["gap_7_9_vacias"]==0.316 and c0["gap_7_9_solo_1a"]==0.304 and c0["gap_7_9_risp"]==0.409
    assert c0["interaction_7_9"]==0.093 and c0["interaction_1_3"]==-0.155
    c1=D["contrasts"][1]
    assert c1["gap_7_9_ganando5"]==0.081 and c1["gap_7_9_cerrado"]==-0.012
    inn={x["phase"]:x for x in D["inning_contrasts"]}
    assert inn["Entrada 8"]["gap_ganando5_cerrado_risp"]==0.486
    assert inn["Extras 10+"]["gap_risp_vacias_perdiendo5"] is None
    print("OK test_mlb_pitch_entropy_inning_exact_base_score_bip")
if __name__=="__main__": main()
