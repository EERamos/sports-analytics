#!/usr/bin/env python3
"""Tests pieza 276: entropía por compactez de posesión (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_compactness.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["total_passes"]==68515 and D["meta"]["possessions_with_pass"]==10457
    b={x["band"]:x for x in D["by_band"]}
    assert sum(x["passes"] for x in b.values())==68515
    assert b["lt100"]["joint_entropy_bits"]==4.213 and b["250_500"]["joint_entropy_bits"]==5.227
    assert b["1000p"]["joint_entropy_bits"]==5.421
    assert b["100_250"]["complete_pct"]==0.8928 and b["1000p"]["complete_pct"]==0.5511
    c=D["contrasts"][0]
    assert c["muy_dispersa_menos_muy_compacta"]==1.208
    assert c["media_menos_muy_compacta"]==1.014 and c["media_menos_muy_dispersa"]==-0.194
    assert len(D["cells_origin"])==15
    print("OK test_wc2022_pass_entropy_possession_compactness")
if __name__=="__main__": main()
