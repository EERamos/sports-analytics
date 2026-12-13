#!/usr/bin/env python3
"""Tests pieza 303: entropía día x conteo BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_weekday_count.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["bip"]==123869 and D["meta"]["small_cells"]==0
    assert D["meta"]["state_small_cells"]==12
    assert sum(x["bip"] for x in D["cells"])==123869 and len(D["cells"])==21
    z={(x["weekday"],x["pool"]):x for x in D["cells"]}
    assert z[("Domingo","dos_strikes")]["entropy_bits"]==2.915
    assert z[("Miércoles","bateador")]["entropy_bits"]==2.178
    c=D["contrasts"][1]
    assert c["entre_semana"]==0.662 and c["fin_semana"]==0.655
    assert D["contrasts"][0]["interaction_2strikes_menos_bateador"]==-0.007
    print("OK test_mlb_pitch_entropy_weekday_count")
if __name__=="__main__": main()
