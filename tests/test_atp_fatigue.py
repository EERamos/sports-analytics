#!/usr/bin/env python3
"""Tests pieza 69: carga/fatiga ATP vs Elo (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_fatigue.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["eval_matches"]==28931
    assert "Sin fecha exacta" in m["limit_label"] and "proxy" in m["limit_label"]
    p={x["group"]:x for x in D["prior14"]}
    assert p["0"]["residual_per_100"]<-1.5<p["3–4"]["residual_per_100"]
    assert sum(x["n"] for x in D["prior14"])==2*28931
    d={x["group"]:x for x in D["diff_prior14"]}
    assert d["≥+2"]["residual_per_100"]>3 and d["≤−2"]["residual_per_100"]<-3
    assert abs(d["≥+2"]["residual_per_100"]+d["≤−2"]["residual_per_100"])<0.01
    mins={x["group"]:x for x in D["in_minutes"]}
    assert mins["500+"]["residual_per_100"]<0<mins["1–120"]["residual_per_100"]
    slam=[x for x in D["slam_in_tourney"] if x["group"].startswith("Grand Slam")]
    assert all(abs(x["residual_per_100"])<0.5 for x in slam)
    print("OK test_atp_fatigue")
if __name__=="__main__": main()
