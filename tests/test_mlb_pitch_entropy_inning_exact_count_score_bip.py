#!/usr/bin/env python3
"""Tests pieza 355: entropía entrada exacta x conteo x marcador BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_inning_exact_count_score.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123869 and m["cells_total"]==150 and m["small_cells"]==78
    assert len(m["absent_cells"])==1 and m["absent_cells"][0]["score"]=="perdiendo5"
    assert sum(c["bip"] for c in D["cells"])==123869
    gap=D["contrasts"][0]
    assert gap["gap_7_9_cerrado"]==0.056 and gap["gap_7_9_ganando5"]==-0.102
    assert gap["interaction_ganando5_7_9"]==-0.158 and gap["interaction_ganando5_1_3"]==-0.026
    assert D["contrasts"][1]["gap_7_9_bateador"]==0.525
    assert D["contrasts"][1]["gap_7_9_temprano"]==0.381
    assert D["correlations"][3]["r"]==-0.395
    print("OK test_mlb_pitch_entropy_inning_exact_count_score_bip")
if __name__=="__main__": main()
