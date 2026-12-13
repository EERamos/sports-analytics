#!/usr/bin/env python3
"""Tests pieza 256: entropía por velocidad de posesión (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_speed.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["total_passes"]==68515 and D["meta"]["passes_analyzed"]==68356
    assert D["meta"]["passes_excluded_zero_duration"]==159
    assert D["meta"]["possessions_zero_duration"]==159
    b={x["band"]:x for x in D["by_band"]}
    assert sum(x["passes"] for x in b.values())==68356
    assert b["lt020"]["joint_entropy_bits"]==5.398 and b["060p"]["joint_entropy_bits"]==4.449
    c=D["contrasts"][0]
    assert c["rapida060p_menos_lenta_lt020"]==-0.949
    assert c["primer_pase_rapida_menos_lenta"]==-0.857
    assert c["solo_3mas_rapida_menos_lenta"]==-1.031
    assert len(D["cells_origin"])==15
    print("OK test_wc2022_pass_entropy_possession_speed")
if __name__=="__main__": main()
