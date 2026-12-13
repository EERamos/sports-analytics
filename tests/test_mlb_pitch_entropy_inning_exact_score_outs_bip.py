#!/usr/bin/env python3
"""Tests pieza 343: entropía entrada exacta x marcador x outs BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_inning_exact_score_outs.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123869 and m["cells_total"]==150 and m["small_cells"]==62
    assert len(m["absent_cells"])==1 and len(D["cells"])==149
    assert sum(c["bip"] for c in D["cells"])==123869
    gap=D["contrasts"][0]
    assert (gap["gap_7_9_0outs"],gap["gap_7_9_1outs"],gap["gap_7_9_2outs"])==(0.336,0.354,0.353)
    assert gap["interaction_7_9"]==0.017 and gap["gap_10p_0outs"] is None
    assert D["contrasts"][1]["gap_7_9_0outs"]==-0.048
    inn={x["phase"]:x for x in D["inning_contrasts"]}
    assert inn["Entrada 8"]["gap_ganando5_cerrado_2outs"]==0.444
    assert inn["Entrada 1"]["bip_ganando5_0outs"]==2
    assert D["correlations"][3]["r"]==-0.512
    print("OK test_mlb_pitch_entropy_inning_exact_score_outs_bip")
if __name__=="__main__": main()
