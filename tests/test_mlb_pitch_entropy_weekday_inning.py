#!/usr/bin/env python3
"""Tests pieza 275: entropía día x entrada BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_weekday_inning.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["bip"]==123869
    assert len(D["cells"])==28 and D["meta"]["absent_cells"]==[]
    assert D["meta"]["small_cells"]==7
    assert sum(x["bip"] for x in D["cells"])==123869
    c=D["contrasts"][0]
    assert c["p1_3"]==0.013 and c["p7_9"]==-0.008 and c["p10p"]==-0.023
    assert c["interaction_7_9_menos_1_3"]==-0.021
    d={x["weekday"]:x for x in D["day_contrasts"]}
    assert d["Lunes"]["entropy_7_9_menos_1_3"]==0.083
    assert d["Domingo"]["entropy_7_9_menos_1_3"]==-0.023
    print("OK test_mlb_pitch_entropy_weekday_inning")
if __name__=="__main__": main()
