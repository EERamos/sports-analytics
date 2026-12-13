#!/usr/bin/env python3
"""Tests pieza 103: primera entrada MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_first_inning.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123430 and m["first_inning_bip"]==13555
    b={x["group"]:x for x in D["bands"]}
    assert b["1ª entrada"]["xwoba"]>b["7ª-9ª"]["xwoba"]
    assert b["1ª entrada"]["hr_pct"]>b["7ª-9ª"]["hr_pct"]
    assert sum(x["n"] for x in D["bands"])==123430
    o={x["group"]:x for x in D["order_groups"]}
    assert o["1er lanzamiento · 1ª ent."]["xwoba"]>0.4
    assert D["teams"][0]["team"]=="BAL"
    print("OK test_mlb_first_inning")
if __name__=="__main__": main()
