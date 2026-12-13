#!/usr/bin/env python3
"""Tests pieza 287: entropía mes x outs BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_month_outs.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["bip"]==123869 and D["meta"]["small_cells"]==0
    assert D["meta"]["state_small_cells"]==6 and len(D["cells"])==21
    assert sum(x["bip"] for x in D["cells"])==123869
    assert D["contrasts"][0]["interaction_2outs_menos_0"]==-0.01
    assert D["contrasts"][1]["primera_mitad"]==0.028
    assert D["contrasts"][1]["segunda_mitad"]==0.018
    mc={x["month"]:x for x in D["month_contrasts"]}
    assert mc["Septiembre"]["entropy_2outs_menos_0"]==0.003
    assert mc["Marzo"]["entropy_2outs_menos_0"]==0.099
    print("OK test_mlb_pitch_entropy_month_outs")
if __name__=="__main__": main()
