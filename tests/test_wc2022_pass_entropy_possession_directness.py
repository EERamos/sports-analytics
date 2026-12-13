#!/usr/bin/env python3
"""Tests pieza 260: entropía por directividad de posesión (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_directness.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["total_passes"]==68515 and D["meta"]["passes_analyzed"]==68515
    assert D["meta"]["possessions_with_pass"]==10457
    b={x["band"]:x for x in D["by_band"]}
    assert sum(x["passes"] for x in b.values())==68515
    assert b["neg"]["joint_entropy_bits"]==5.168 and b["600p"]["joint_entropy_bits"]==5.347
    assert b["000_200"]["joint_entropy_bits"]==5.111
    c=D["contrasts"][0]
    assert c["directa600p_menos_negativa"]==0.179
    assert c["primer_pase_directa_menos_negativa"]==0.876
    assert c["solo_3mas_directa_menos_negativa"]==0.124
    assert c["nace_ataque_directa_menos_negativa"]==-1.387
    assert len(D["cells_origin"])==15
    print("OK test_wc2022_pass_entropy_possession_directness")
if __name__=="__main__": main()
