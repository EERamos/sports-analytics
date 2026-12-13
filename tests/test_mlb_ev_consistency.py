#!/usr/bin/env python3
"""Tests pieza 59: consistencia EV MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_ev_consistency.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123430 and "Condicional a contacto" in m["limit_label"]
    assert D["league"]["percentiles"]["p90"]>104 and D["league"]["skew"]<-1
    p=D["persistence"]; assert p["p90_ev"]["r"]>0.88>p["mean_ev"]["r"]>0.8
    pr=D["predictive"]
    assert pr["p90_ev"]["r_half_to_other_xwoba"]>pr["mean_ev"]["r_half_to_other_xwoba"]
    assert abs(pr["sd_ev"]["r_half_to_other_xwoba"])<0.1
    top=D["batters"][0]; assert top["player"]=="Cruz, Oneil" and top["p90_ev"]>111
    arraez=[b for b in D["batters"] if b["player"]=="Arraez, Luis"][0]
    assert arraez["p90_minus_mean"]<11.5
    print("OK test_mlb_ev_consistency")
if __name__=="__main__": main()
