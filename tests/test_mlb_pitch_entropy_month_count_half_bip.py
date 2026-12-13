#!/usr/bin/env python3
"""Tests pieza 419: entropía mes x conteo x mitad BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_month_count_half.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123869 and len(D["cells"])==42
    assert m["small_cells"]==2 and m["state_small_cells"]==34 and len(m["absent_cells"])==0
    assert sum(c["bip"] for c in D["cells"])==123869
    c={x["count_pool"]:x for x in D["contrasts"]}
    assert c["bateador"]["baja_menos_alta_primera_mitad"]==-0.056
    assert c["bateador"]["baja_menos_alta_segunda_mitad"]==0.076
    assert c["bateador"]["interaction_baja_menos_alta"]==0.132
    assert c["temprano"]["interaction_baja_menos_alta"]==0.04
    assert c["dos_strikes"]["baja_menos_alta_segunda_mitad"]==0.011
    mc={(x["month"],x["count_pool"]):x for x in D["month_contrasts"]}
    assert mc[("Agosto","bateador")]["entropy_baja_menos_alta"]==0.14
    assert mc[("Julio","temprano")]["entropy_baja_menos_alta"]==0.085
    print("OK test_mlb_pitch_entropy_month_count_half_bip")
if __name__=="__main__": main()
