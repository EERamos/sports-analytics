#!/usr/bin/env python3
"""Tests pieza 264: entropía por ancho de posesión (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_width.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["total_passes"]==68515 and D["meta"]["passes_analyzed"]==68515
    assert D["meta"]["possessions_with_pass"]==10457
    b={x["band"]:x for x in D["by_band"]}
    assert sum(x["passes"] for x in b.values())==68515
    assert b["lt20"]["joint_entropy_bits"]==4.511 and b["40_60"]["joint_entropy_bits"]==5.354
    assert b["72p"]["joint_entropy_bits"]==5.175
    c=D["contrasts"][0]
    assert c["ancha72p_menos_estrecha"]==0.664
    assert c["banda40_60_menos_estrecha"]==0.843
    assert c["primer_pase_ancha_menos_estrecha"]==0.231
    assert c["solo_3mas_ancha_menos_estrecha"]==0.947
    assert c["nace_ataque_ancha_menos_estrecha"]==3.074
    assert len(D["cells_origin"])==15
    print("OK test_wc2022_pass_entropy_possession_width")
if __name__=="__main__": main()
