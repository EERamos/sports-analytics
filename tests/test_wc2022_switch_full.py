#!/usr/bin/env python3
"""Tests pieza 168: switch estricto denominador completo WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_switch_full.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["total_passes"]==68515 and m["strict_switches"]==1940
    assert sum(x["n"] for x in D["comparison"])==68515
    assert sum(x["n"] for x in D["by_origin"])==1940
    assert sum(x["n"] for x in D["by_dy"])==1940
    c={x["key"]:x for x in D["comparison"]}
    assert c["dy30_no_estricto"]["xt_per_attempt"]>4*c["switch_estricto"]["xt_per_attempt"]
    assert c["switch_estricto"]["complete_pct"]>c["dy30_no_estricto"]["complete_pct"]
    print("OK test_wc2022_switch_full")
if __name__=="__main__": main()
