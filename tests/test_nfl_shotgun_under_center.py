#!/usr/bin/env python3
"""Tests pieza 142: shotgun NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_shotgun_under_center.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["plays"]==192048
    assert abs(m["overall"]["shotgun_pct"]-0.6753)<0.002
    by={x["group"]:x for x in D["by_type"]}
    assert abs(by["Bajo centro · Pase"]["epa_per_play"]-0.0852)<0.002
    assert by["Bajo centro · Pase"]["epa_adj"]>by["Shotgun · Pase"]["epa_adj"]
    assert by["Shotgun · Carrera"]["epa_adj"]>by["Bajo centro · Carrera"]["epa_adj"]
    assert sum(x["n"] for x in D["by_formation"])==192048
    assert D["teams"][0]["team"]=="PHI" and D["teams"][-1]["team"]=="DET"
    print("OK test_nfl_shotgun_under_center")
if __name__=="__main__": main()
