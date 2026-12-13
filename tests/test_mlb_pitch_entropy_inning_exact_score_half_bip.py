#!/usr/bin/env python3
"""Tests pieza 375: entropía entrada exacta x marcador x mitad BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_inning_exact_score_half.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123869 and m["cells_total"]==100
    assert m["small_cells"]==23 and len(m["absent_cells"])==8
    assert sum(c["bip"] for c in D["cells"])==123869
    gap=D["contrasts"][0]
    assert gap["gap_7_9_alta"]==0.307 and gap["gap_7_9_baja"]==0.39
    assert gap["gap_1_3_alta"]==-0.02 and gap["interaction_baja_7_9"]==0.083
    ic={x["phase"]:x for x in D["inning_contrasts"]}
    assert ic["Entrada 8"]["gap_ganando5_cerrado_baja"]==0.481
    assert ic["Entrada 9"]["gap_ganando5_cerrado_alta"]==0.419
    assert ic["Entrada 9"]["gap_ganando5_cerrado_baja"] is None
    assert D["correlations"][3]["r"]==-0.461
    print("OK test_mlb_pitch_entropy_inning_exact_score_half_bip")
if __name__=="__main__": main()
