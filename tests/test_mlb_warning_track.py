#!/usr/bin/env python3
"""Tests pieza 91: warning track MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_warning_track.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123430 and m["flies_with_dist"]==33230
    assert m["warning_outs"]==1284 and m["warning_threshold_ft"]==380
    assert sum(x["n"] for x in D["bands"])==33230
    b={x["group"]:x for x in D["bands"]}
    assert b["405+ ft"]["hr_pct"]>0.9>b["375–389 ft"]["hr_pct"]
    sens={x["threshold_ft"]:x for x in D["sensitivity"]}
    assert sens[370]["warning_outs"]>sens[380]["warning_outs"]>sens[390]["warning_outs"]
    assert D["parks"][0]["park"]=="COL" and D["parks"][-1]["park"]=="BOS"
    assert len(D["parks"])==30
    assert D["batters"][0]["warning_outs"]==12
    dg={x["group"]:x for x in D["dist_groups"]}
    assert dg["Jonrón"]["median"]==399.0
    print("OK test_mlb_warning_track")
if __name__=="__main__": main()
