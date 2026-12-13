#!/usr/bin/env python3
"""Tests pieza 119: swing length MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_swing_length.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip_with_swing_length"]==118753
    b={x["group"]:x for x in D["bins"]}
    assert b["7.0–7.5 ft"]["ev"]==max(x["ev"] for x in D["bins"])
    assert b["7.5–8.0 ft"]["xwoba"]==max(x["xwoba"] for x in D["bins"])
    for s in D["strata"][1:]:  # Q2-Q4: largo pierde EV a igual bat speed
        assert s["ev_delta_long_minus_short"]<0 and s["long"]["hr_rate"]>s["short"]["hr_rate"]
    assert m["split_half_length_r"]>0.95
    print("OK test_mlb_swing_length_contact")
if __name__=="__main__": main()
