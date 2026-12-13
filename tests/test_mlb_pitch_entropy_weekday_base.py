#!/usr/bin/env python3
"""Tests pieza 295: entropía día x bases BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_weekday_base.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["bip"]==123869 and D["meta"]["small_cells"]==0
    assert D["meta"]["state_small_cells"]==21 and len(D["cells"])==21
    assert sum(x["bip"] for x in D["cells"])==123869
    c=D["contrasts"][1]
    assert c["entre_semana"]==0.102 and c["fin_semana"]==0.092
    assert D["contrasts"][0]["interaction_risp_menos_vacias"]==-0.01
    print("OK test_mlb_pitch_entropy_weekday_base")
if __name__=="__main__": main()
