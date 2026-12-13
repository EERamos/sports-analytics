#!/usr/bin/env python3
"""Tests pieza 224: entropía del pase por formación (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_formation.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["total_passes"]==68515 and m["formations_qualified"]==9
    assert sum(x["passes"] for x in D["formations"])==68515
    assert sum(x["passes"] for x in D["by_back_line"])==68515
    q=[x for x in D["formations"] if x["passes"]>=1000]
    assert q[0]["formation"]=="4-4-2" and q[0]["joint_entropy_bits"]==5.343
    f433=next(x for x in D["formations"] if x["formation"]=="4-3-3")
    assert f433["joint_entropy_bits"]==5.204 and f433["complete_pct"]==0.8487
    c={x["key"]:x for x in D["correlations"]}
    assert c["joint_entropy_bits"]["r"]==-0.658
    seg={x["group"]:x for x in D["by_segment"]}
    assert seg["Tras cambio táctico"]["joint_entropy_bits"]==5.274
    print("OK test_wc2022_pass_entropy_formation")
if __name__=="__main__": main()
