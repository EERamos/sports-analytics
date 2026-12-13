#!/usr/bin/env python3
"""Tests pieza 252: entropía por duración de posesión (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_duration.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["total_passes"]==68515 and D["meta"]["possessions_with_pass"]==10457
    assert D["meta"]["possessions_spanning_period"]==74
    b={x["band"]:x for x in D["by_band"]}
    assert sum(x["passes"] for x in b.values())==68515
    assert b["lt5"]["joint_entropy_bits"]==4.861 and b["10_20"]["joint_entropy_bits"]==5.286
    assert b["40p"]["joint_entropy_bits"]==5.207
    c=D["contrasts"][0]
    assert c["larga40p_menos_corta_lt5"]==0.346 and c["primer_pase_40p_menos_lt5"]==0.106
    assert len(D["cells_origin"])==15
    print("OK test_wc2022_pass_entropy_possession_duration")
if __name__=="__main__": main()
