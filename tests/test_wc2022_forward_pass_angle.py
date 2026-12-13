#!/usr/bin/env python3
"""Tests pieza 184: pase adelante bandas de ángulo (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_forward_pass_angle.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["total_passes"]==68515 and m["forward"]==42102 and m["non_forward"]==26413
    assert sum(x["n"] for x in D["by_angle"])==42102
    assert sum(x["n"] for x in D["reconciliation"])==68515
    a={x["group"]:x for x in D["by_angle"]}
    assert a["Adelante 0–15°"]["complete_pct"]==0.5938
    assert a["Adelante 45–60°"]["xt_per_attempt"]==max(x["xt_per_attempt"] for x in D["by_angle"])
    assert D["teams"][0]["diagonal_share_of_forward"]==0.3484
    assert D["players"][0]["player"]=="Pedro González López"
    print("OK test_wc2022_forward_pass_angle")
if __name__=="__main__": main()
