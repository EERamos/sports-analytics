#!/usr/bin/env python3
"""Tests pieza 291: entropía mes x conteo BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_month_count.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["bip"]==123869 and D["meta"]["small_cells"]==1
    assert D["meta"]["state_small_cells"]==19 and len(D["state_cells"])==84
    assert sum(x["bip"] for x in D["cells"])==123869 and len(D["cells"])==21
    c=D["contrasts"][1]
    assert c["primera_mitad"]==0.686 and c["segunda_mitad"]==0.629
    assert D["contrasts"][0]["interaction_dos_strikes_menos_bateador"]==-0.057
    m={x["month"]:x for x in D["month_contrasts"]}
    assert m["Agosto"]["entropy_dos_strikes_menos_bateador"]==0.608
    print("OK test_mlb_pitch_entropy_month_count")
if __name__=="__main__": main()
