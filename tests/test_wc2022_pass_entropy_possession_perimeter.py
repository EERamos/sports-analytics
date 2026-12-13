#!/usr/bin/env python3
"""Tests pieza 280: entropía por perímetro proxy de posesión (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_perimeter.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["total_passes"]==68515 and D["meta"]["possessions_with_pass"]==10457
    b={x["band"]:x for x in D["by_band"]}
    assert sum(x["passes"] for x in b.values())==68515
    assert b["lt120"]["joint_entropy_bits"]==4.5 and b["120_200"]["joint_entropy_bits"]==5.295
    assert b["340p"]["joint_entropy_bits"]==5.261
    assert b["lt120"]["shot_possession_pct"]==0.1099 and b["340p"]["shot_possession_pct"]==0.1997
    c=D["contrasts"][0]
    assert c["grande_menos_chico"]==0.761 and c["medio_menos_grande"]==0.0
    assert len(D["cells_origin"])==15
    print("OK test_wc2022_pass_entropy_possession_perimeter")
if __name__=="__main__": main()
