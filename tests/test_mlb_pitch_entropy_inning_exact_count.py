#!/usr/bin/env python3
"""Tests pieza 335: entropía entrada exacta x conteo BIP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pitch_entropy_inning_exact_count.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123869 and m["total_rows"]==124611 and m["small_cells"]==1
    assert len(D["cells"])==30 and sum(c["bip"] for c in D["cells"])==123869
    ic={x["phase"]:x for x in D["inning_contrasts"]}
    assert ic["Entrada 1"]["entropy_dos_strikes_menos_temprano"]==0.191
    assert ic["Entrada 4"]["entropy_dos_strikes_menos_temprano"]==0.02
    assert ic["Entrada 9"]["entropy_dos_strikes_menos_temprano"]==-0.056
    assert ic["Entrada 1"]["entropy_bateador_menos_temprano"]==-0.587
    assert ic["Entrada 9"]["entropy_bateador_menos_temprano"]==-0.629
    assert D["contrasts"][0]["gap_dos_strikes_temprano_slope"]==-0.0225
    assert D["contrasts"][1]["gap_1_3"]==0.124 and D["contrasts"][1]["gap_7_9"]==0.001
    bp={x["pool"]:x for x in D["by_pool"]}
    assert bp["bateador"]["entropy_bits"]==2.234 and bp["dos_strikes"]["entropy_bits"]==2.892
    print("OK test_mlb_pitch_entropy_inning_exact_count")
if __name__=="__main__": main()
