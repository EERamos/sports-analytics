#!/usr/bin/env python3
"""Tests pieza 279: entropía mes x entrada BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_month_inning.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["bip"]==123869 and D["meta"]["small_cells"]==7
    assert D["meta"]["absent_cells"]==[]
    assert sum(x["bip"] for x in D["cells"])==123869
    c=D["contrasts"][0]
    assert c["p1_3"]==-0.006 and c["p4_6"]==-0.027 and c["p7_9"]==0.004
    assert c["interaction_7_9_menos_1_3"]==0.01
    m={x["month"]:x for x in D["month_contrasts"]}
    assert m["Agosto"]["entropy_7_9_menos_1_3"]==0.074
    assert m["Septiembre"]["entropy_7_9_menos_1_3"]==-0.038
    print("OK test_mlb_pitch_entropy_month_inning")
if __name__=="__main__": main()
