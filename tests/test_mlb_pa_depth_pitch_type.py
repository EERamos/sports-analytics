#!/usr/bin/env python3
"""Tests pieza 183: profundidad x tipo proxy (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pa_depth_pitch_type.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["total_rows"]==124611 and m["bip"]==123869
    assert sum(x["n"] for x in D["by_depth"])==123869
    mix={x["type"]:x for x in D["mix"]}
    assert mix["SI"]["share_gap_pp"]==-7.73 and mix["CH"]["share_gap_pp"]==4.72
    assert mix["FF"]["xwoba_deep"]==0.382
    assert D["mix"][0]["type"]=="CH" and D["mix"][-1]["type"]=="SI"
    print("OK test_mlb_pa_depth_pitch_type")
if __name__=="__main__": main()
