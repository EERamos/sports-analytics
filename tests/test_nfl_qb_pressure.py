#!/usr/bin/env python3
"""Tests pieza 54: presión QB proxy (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_qb_pressure.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["dropbacks"]==110052
    assert "hurries" in m["proxy_label"]
    s={r["state"]:r for r in D["by_state"]}
    assert sum(r["n"] for r in s.values())==110052
    assert s["clean"]["epa_per"]>0.1 and s["hit"]["epa_per"]<-0.15 and s["sack"]["epa_per"]<-1.3
    assert s["hit"]["int_rate"]>2*s["clean"]["int_rate"]-0.002
    assert D["context"]["third_long_hit_sack_rate"]>0.22
    assert D["context"]["first_down_hit_sack_rate"]<0.14
    assert D["persistence"]["qb"]["r"]>D["persistence"]["team"]["r"]
    assert D["qbs"][0]["qb"]=="D.Prescott" and D["qbs"][-1]["qb"]=="T.Heinicke"
    print("OK test_nfl_qb_pressure")
if __name__=="__main__": main()
