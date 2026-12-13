#!/usr/bin/env python3
"""Tests pieza 176: pase hacia atrás denominador completo (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_backward_pass_full.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["total_passes"]==68515 and m["backward"]==25805
    assert sum(x["n"] for x in D["comparison"])==68515
    assert sum(x["n"] for x in D["by_depth"])==25805
    c={x["group"]:x for x in D["comparison"]}
    assert c["Hacia atrás (Δx<0)"]["complete_pct"]==0.9344
    assert c["Hacia atrás (Δx<0)"]["xt_per_attempt"]<c["Adelante (Δx≥5)"]["xt_per_attempt"]
    assert D["teams"][0]["team"]=="Spain" and D["teams"][0]["back_share_of_all"]==0.4348
    print("OK test_wc2022_backward_pass_full")
if __name__=="__main__": main()
