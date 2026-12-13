#!/usr/bin/env python3
"""Tests pieza 284: entropía por forma de posesión (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_shape.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["total_passes"]==68515 and D["meta"]["passes_analyzed"]==68502
    assert D["meta"]["possessions_with_pass"]==10444
    b={x["band"]:x for x in D["by_band"]}
    assert sum(x["passes"] for x in b.values())==68502
    assert b["04_07"]["joint_entropy_bits"]==5.331 and b["lt04"]["joint_entropy_bits"]==5.05
    assert b["15p"]["joint_entropy_bits"]==5.032 and b["15p"]["shot_possession_pct"]==0.1571
    c=D["contrasts"][0]
    assert c["ancha_menos_vertical"]==-0.018 and c["equilibrada_menos_ancha"]==0.213
    assert len(D["cells_origin"])==15 and len(D["midsize_only"])==5
    print("OK test_wc2022_pass_entropy_possession_shape")
if __name__=="__main__": main()
