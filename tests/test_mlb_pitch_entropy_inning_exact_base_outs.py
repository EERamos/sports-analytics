#!/usr/bin/env python3
"""Tests pieza 339: entropía triple entrada x bases x outs BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_inning_exact_base_outs.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123869 and m["cells_total"]==90 and m["small_cells"]==10
    assert m["absent_cells"]==[]
    assert sum(c["bip"] for c in D["cells"])==123869
    ic={x["phase"]:x for x in D["inning_contrasts"]}
    assert ic["Entrada 1"]["gap_risp_vacias_0outs"]==0.332
    assert ic["Entrada 1"]["gap_risp_vacias_2outs"]==0.116
    assert ic["Entrada 1"]["interaction_risp_gap_2outs_menos_0outs"]==-0.216
    assert ic["Entrada 9"]["interaction_risp_gap_2outs_menos_0outs"]==-0.005
    assert D["contrasts"][2]["slope_0outs"]==-0.0225
    assert D["contrasts"][2]["slope_interaction"]==0.0163
    assert D["contrasts"][0]["interaction_1_3"]==-0.096
    print("OK test_mlb_pitch_entropy_inning_exact_base_outs")
if __name__=="__main__": main()
