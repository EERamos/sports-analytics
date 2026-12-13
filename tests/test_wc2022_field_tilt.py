#!/usr/bin/env python3
"""Tests pieza 116: field tilt WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_field_tilt.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["ft_actions"]==27576 and m["all_actions"]==122279
    s={x["group"]:x for x in D["states"]}
    assert abs(s["−1"]["tilt"]+s["+1"]["tilt"]-1)<0.001  # pareado por construccion
    assert s["−1"]["tilt"]>0.58 and s["−1"]["xg_share"]<s["−1"]["tilt"]
    late={x["state"]:x for x in D["phases"] if x["phase"]=="60+"}
    assert late["−1"]["tilt"]>0.67 and late["+1"]["tilt"]<0.33
    assert D["teams"][0]["team"]=="Spain" and D["teams"][-1]["team"]=="Costa Rica"
    print("OK test_wc2022_field_tilt")
if __name__=="__main__": main()
