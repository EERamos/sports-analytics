#!/usr/bin/env python3
"""Tests pieza 311: entropía mes x marcador BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_month_score.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["bip"]==123869 and D["meta"]["small_cells"]==2
    assert D["meta"]["state_small_cells"]==4 and D["meta"]["absent_cells"]==[]
    assert len(D["cells"])==35 and sum(c["bip"] for c in D["cells"])==123869
    c=D["contrasts"][1]
    assert c["ganando5_primera_mitad"]==0.194 and c["ganando5_segunda_mitad"]==0.239
    assert D["contrasts"][0]["interaction_ganando5_menos_cerrado"]==0.045
    m={x["month"]:x for x in D["month_contrasts"]}
    assert m["Agosto"]["entropy_ganando5"]==3.156
    assert m["Agosto"]["entropy_ganando5_menos_cerrado"]==0.343
    assert m["Septiembre"]["entropy_ganando5_menos_cerrado"]==0.075
    print("OK test_mlb_pitch_entropy_month_score_bip")
if __name__=="__main__": main()
