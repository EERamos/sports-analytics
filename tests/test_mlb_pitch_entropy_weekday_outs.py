#!/usr/bin/env python3
"""Tests pieza 299: entropía día × outs BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_weekday_outs.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["bip"]==123869 and D["meta"]["small_cells"]==0
    assert len(D["cells"])==21 and sum(x["bip"] for x in D["cells"])==123869
    assert D["contrasts"][0]["interaction_2_menos_0"]==0.018
    assert D["contrasts"][1]["entre_semana"]==0.017 and D["contrasts"][1]["fin_semana"]==0.035
    w={x["weekday"]:x for x in D["weekday_contrasts"]}
    assert w["Domingo"]["entropy_2_menos_0"]==0.064 and w["Martes"]["entropy_2_menos_0"]==-0.005
    assert len(D["state_cells"])==63 and D["meta"]["state_small_cells"]==1
    print("OK test_mlb_pitch_entropy_weekday_outs")
if __name__=="__main__": main()
