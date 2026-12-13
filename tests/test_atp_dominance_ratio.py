#!/usr/bin/env python3
"""Tests pieza 101: Dominance Ratio ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_dominance_ratio.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==27056
    assert abs(m["league"]["dominance_ratio"]-1.0)<0.001
    assert m["persistence"]["dr_r"]>0.7 and m["persistence"]["pairs"]==688
    assert D["players"][0]["player"]=="Roger Federer"
    assert D["recent"][0]["player"]=="Jannik Sinner"
    assert D["recent"][0]["dominance_ratio"]>1.4
    assert D["quintiles"][-1]["win_pct_next"]>D["quintiles"][0]["win_pct_next"]+0.2
    print("OK test_atp_dominance_ratio")
if __name__=="__main__": main()
