#!/usr/bin/env python3
"""Tests pieza 415: entropía mes x bases x mitad BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_month_bases_half.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123869 and len(D["cells"])==42
    assert m["small_cells"]==4 and m["state_small_cells"]==10 and len(m["absent_cells"])==0
    assert sum(c["bip"] for c in D["cells"])==123869
    c={x["bases"]:x for x in D["contrasts"]}
    assert c["risp"]["baja_menos_alta_primera_mitad"]==-0.033
    assert c["risp"]["baja_menos_alta_segunda_mitad"]==0.041
    assert c["risp"]["interaction_baja_menos_alta"]==0.074
    assert c["vacias"]["interaction_baja_menos_alta"]==0.015
    assert c["solo_1a"]["baja_menos_alta_segunda_mitad"]==0.002
    mc={(x["month"],x["bases"]):x for x in D["month_contrasts"]}
    assert mc[("Julio","risp")]["entropy_baja_menos_alta"]==0.109
    assert mc[("Julio","vacias")]["entropy_baja_menos_alta"]==0.066
    print("OK test_mlb_pitch_entropy_month_bases_half_bip")
if __name__=="__main__": main()
