#!/usr/bin/env python3
"""Tests pieza 232: entropía del pase por banda de minuto (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_minute_band.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["total_passes"]==68515
    assert sum(x["passes"] for x in D["by_band"])==68515
    assert sum(x["passes"] for x in D["by_period"])==68515
    b={x["band"]:x for x in D["by_band"]}
    assert b["90+ reg."]["joint_entropy_bits"]==5.322 and b["90+ reg."]["passes"]==4043
    assert b["15–29"]["joint_entropy_bits"]==5.206 and b["Prórroga 2"]["joint_entropy_bits"]==5.159
    assert D["teams"][0]["team"]=="Spain" and D["teams"][0]["entropy_gap_bits"]==0.206
    print("OK test_wc2022_pass_entropy_minute_band")
if __name__=="__main__": main()
