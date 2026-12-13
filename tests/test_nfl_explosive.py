#!/usr/bin/env python3
"""Tests pieza 106: explosivas NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_explosive.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["plays"]==192048 and m["explosive"]==18479
    assert m["pass_explosive"]+m["run_explosive"]==18479
    k={x["group"]:x for x in D["kinds"]}
    assert k["Pase explosivo (20+)"]["epa_mean"]>2.0
    assert k["Pase no explosivo"]["epa_mean"]<0
    p=m["persistence"]; assert p["pairs"]==128 and p["def_pass_r"]<0.15<p["off_r"]
    assert D["quintiles_off"][-1]["next_rate"]<D["quintiles_off"][-1]["rate"]
    assert D["teams_2026"][0]["team"]=="SF"
    assert len(D["teams_2026"])==32
    print("OK test_nfl_explosive")
if __name__=="__main__": main()
