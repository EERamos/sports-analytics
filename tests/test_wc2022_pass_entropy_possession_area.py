#!/usr/bin/env python3
"""Tests pieza 272: entropía por área de posesión (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_area.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["total_passes"]==68515 and D["meta"]["passes_analyzed"]==68515
    assert D["meta"]["possessions_with_pass"]==10457
    b={x["band"]:x for x in D["by_band"]}
    assert sum(x["passes"] for x in b.values())==68515
    assert b["lt500"]["joint_entropy_bits"]==4.408 and b["1500_3000"]["joint_entropy_bits"]==5.299
    assert b["5000p"]["joint_entropy_bits"]==5.275
    c=D["contrasts"][0]
    assert c["area5000p_menos_chica"]==0.867
    assert c["primer_pase_area5000p_menos_chica"]==0.542
    assert c["solo_3mas_area5000p_menos_chica"]==1.315
    assert c["nace_ataque_area5000p_menos_chica"]==2.68
    assert len(D["cells_origin"])==15
    print("OK test_wc2022_pass_entropy_possession_area")
if __name__=="__main__": main()
