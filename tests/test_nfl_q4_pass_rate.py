#!/usr/bin/env python3
"""Tests pieza 118: Q4 pass rate NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_q4_pass.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["plays"]==191301 and m["q4_plays"]==51547
    assert m["q4_trailing"]["pass_rate"]>0.73 and m["q4_leading"]["pass_rate"]<0.38
    d={x["group"]:x for x in D["by_diff"]}
    assert d["−16 a −9"]["q4"]["pass_rate"]>d["≤−17"]["q4"]["pass_rate"]  # maximo no en paliza
    assert d["−16 a −9"]["pass_rate_delta"]>0.18
    assert m["q4_trailing"]["epa_pass"]<m["q4_trailing"]["epa_run"]
    assert D["teams"][0]["team"]=="LV" and D["teams"][0]["season"]==2024
    print("OK test_nfl_q4_pass_rate")
if __name__=="__main__": main()
