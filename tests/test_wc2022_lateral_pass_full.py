#!/usr/bin/env python3
"""Tests pieza 180: pase lateral dominante denominador completo (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_lateral_pass_full.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["total_passes"]==68515 and m["lateral"]==36532
    assert sum(x["n"] for x in D["comparison"])==68515
    assert sum(x["n"] for x in D["by_width"])==36532
    assert sum(x["n"] for x in D["by_direction"])==36532
    c={x["group"]:x for x in D["comparison"]}
    assert c["Lateral dominante (|Δy|>|Δx|)"]["complete_pct"]==0.8749
    d={x["group"]:x for x in D["by_direction"]}
    assert d["Hacia el centro"]["xt_per_attempt"]>0>d["Hacia la banda"]["xt_per_attempt"]
    assert D["teams"][0]["team"]=="Spain" and D["teams"][0]["lateral_share_of_all"]==0.6308
    print("OK test_wc2022_lateral_pass_full")
if __name__=="__main__": main()
