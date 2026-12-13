#!/usr/bin/env python3
"""Tests pieza 244: entropía por origen de la posesión (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_origin.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["total_passes"]==68515 and D["meta"]["possessions_with_pass"]==10457
    assert sum(x["passes"] for x in D["by_origin_third"])==68515
    assert sum(x["passes"] for x in D["cells"])==68515 and len(D["cells"])==9
    t={x["origin_third"]:x for x in D["by_origin_third"]}
    assert t["Ataque"]["joint_entropy_bits"]==4.799 and t["Defensivo"]["joint_entropy_bits"]==5.249
    assert t["Ataque"]["shot_possession_pct"]==0.2289
    c={x["key"]:x for x in D["contrasts"]}
    assert c["joint_entropy_bits"]["ataque_menos_defensivo"]==-0.45
    assert c["joint_entropy_bits"]["central_menos_canal"]==0.163
    print("OK test_wc2022_pass_entropy_possession_origin")
if __name__=="__main__": main()
