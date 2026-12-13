#!/usr/bin/env python3
"""Tests pieza 93: aces/dominio ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_ace_dominance.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==27035 and m["league"]["ace"]==347541
    assert abs(m["league"]["ace_pct"]-0.0787)<0.001
    surf={x["group"]:x for x in D["by_surface"]}
    assert surf["Hierba"]["ace_pct"]>surf["Dura"]["ace_pct"]>surf["Arcilla"]["ace_pct"]
    assert D["players_top"][0]["player"]=="John Isner"
    assert D["persistence"]["ace_pct_corr"]>0.9
    assert D["height_bands"][-1]["ace_pct"]>D["height_bands"][0]["ace_pct"]*2
    print("OK test_atp_ace_dominance")
if __name__=="__main__": main()
