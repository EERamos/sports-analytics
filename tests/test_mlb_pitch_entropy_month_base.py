#!/usr/bin/env python3
"""Tests pieza 283: entropía mes x bases BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_month_base.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["bip"]==123869 and D["meta"]["small_cells"]==0
    assert D["meta"]["state_small_cells"]==19
    assert sum(x["bip"] for x in D["cells"])==123869 and len(D["cells"])==21
    c=D["contrasts"][0]
    assert c["vacias"]==-0.013 and c["risp"]==-0.013 and c["interaction_risp_menos_vacias"]==0.0
    assert D["contrasts"][1]["primera_mitad"]==0.099 and D["contrasts"][1]["segunda_mitad"]==0.099
    m={x["month"]:x for x in D["month_contrasts"]}
    assert m["Marzo"]["entropy_risp_menos_vacias"]==0.169
    assert m["Septiembre"]["entropy_risp_menos_vacias"]==0.078
    print("OK test_mlb_pitch_entropy_month_base")
if __name__=="__main__": main()
