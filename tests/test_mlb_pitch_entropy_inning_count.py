#!/usr/bin/env python3
"""Tests pieza 315: entropía entrada x conteo BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_inning_count.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["bip"]==123869 and D["meta"]["small_cells"]==1
    assert D["meta"]["state_small_cells"]==15 and D["meta"]["exact_small_cells"]==1
    assert sum(x["bip"] for x in D["cells"])==123869 and len(D["cells"])==12
    pc={x["phase"]:x for x in D["phase_contrasts"]}
    assert pc["Entradas 1–3"]["entropy_dos_strikes_menos_temprano"]==0.124
    assert pc["Entradas 4–6"]["entropy_dos_strikes_menos_temprano"]==0.068
    assert pc["Entradas 7–9"]["entropy_dos_strikes_menos_temprano"]==0.001
    assert pc["Extras 10+"]["entropy_dos_strikes_menos_temprano"]==-0.064
    assert D["contrasts"][0]["interaction_dos_strikes_menos_temprano"]==-0.097
    assert D["contrasts"][1]["bateador_primera_mitad"]==-0.601
    assert len(D["exact_inning_cells"])==30 and len(D["state_cells"])==48
    print("OK test_mlb_pitch_entropy_inning_count")
if __name__=="__main__": main()
