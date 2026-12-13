#!/usr/bin/env python3
"""Tests pieza 263: entropía conteo x marcador BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_count_score_diff.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["bip"]==123869 and len(D["cells"])==84
    assert sum(x["bip"] for x in D["cells"])==123869
    assert sum(1 for x in D["cells"] if x["small_cell"])==15
    c=D["contrasts"][0]
    assert c["cerrado"]==0.265 and c["paliza_favor"]==0.077 and c["paliza_contra"]==0.318
    assert c["interaction_favor_menos_cerrado"]==-0.188
    top=max(D["cells"],key=lambda x:x["entropy_bits"])
    assert top["group"].startswith("0-1") and top["entropy_bits"]==3.171
    print("OK test_mlb_pitch_entropy_count_score_diff")
if __name__=="__main__": main()
