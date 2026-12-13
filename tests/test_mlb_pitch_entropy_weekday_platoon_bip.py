#!/usr/bin/env python3
"""Tests pieza 399: entropía día x platoon BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_weekday_platoon.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123869 and m["small_cells"]==0 and m["state_small_cells"]==0
    assert m["absent_cells"]==[] and len(D["cells"])==14 and len(D["state_cells"])==28
    assert sum(c["bip"] for c in D["cells"])==123869
    assert D["contrasts"][0]["mismo"]==0.014 and D["contrasts"][0]["contrario"]==-0.008
    assert D["contrasts"][0]["interaction_contrario_menos_mismo"]==-0.022
    assert D["contrasts"][1]["contrario_menos_mismo_entre_semana"]==0.09
    assert D["contrasts"][1]["contrario_menos_mismo_fin_semana"]==0.068
    gaps=[x["entropy_contrario_menos_mismo"] for x in D["weekday_contrasts"]]
    assert min(gaps)==0.058 and max(gaps)==0.11
    assert D["correlations"][0]["r"]==0.958
    print("OK test_mlb_pitch_entropy_weekday_platoon_bip")
if __name__=="__main__": main()
