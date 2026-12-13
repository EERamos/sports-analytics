#!/usr/bin/env python3
"""Tests pieza 411: entropía mes x outs x mitad BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_month_outs_half.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123869 and m["small_cells"]==0 and m["absent_cells"]==[]
    assert m["state_small_cells"]==12 and len(D["cells"])==42
    assert sum(c["bip"] for c in D["cells"])==123869
    con={x["outs"]:x for x in D["contrasts"]}
    assert con[0]["baja_menos_alta_segunda_mitad"]==0.035
    assert con[1]["baja_menos_alta_segunda_mitad"]==0.003
    assert con[2]["baja_menos_alta_segunda_mitad"]==0.035
    assert con[2]["interaction_baja_menos_alta"]==0.05
    jul=[x for x in D["month_contrasts"] if x["month"]=="Julio"]
    assert [x["entropy_baja_menos_alta"] for x in jul]==[0.076,0.049,0.065]
    print("OK test_mlb_pitch_entropy_month_outs_half_bip")
if __name__=="__main__": main()
