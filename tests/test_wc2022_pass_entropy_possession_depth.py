#!/usr/bin/env python3
"""Tests pieza 268: entropía por profundidad de posesión (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_depth.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["total_passes"]==68515 and D["meta"]["passes_analyzed"]==68515
    assert D["meta"]["possessions_with_pass"]==10457
    b={x["band"]:x for x in D["by_band"]}
    assert sum(x["passes"] for x in b.values())==68515
    assert b["lt20"]["joint_entropy_bits"]==4.379 and b["80_100"]["joint_entropy_bits"]==5.335
    assert b["100p"]["joint_entropy_bits"]==5.305
    c=D["contrasts"][0]
    assert c["profunda100p_menos_corta"]==0.926
    assert c["primer_pase_profunda_menos_corta"]==0.479
    assert c["solo_3mas_profunda_menos_corta"]==1.138
    assert c["nace_ataque_profunda_menos_corta"]==2.649
    assert len(D["cells_origin"])==15
    print("OK test_wc2022_pass_entropy_possession_depth")
if __name__=="__main__": main()
