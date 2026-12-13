#!/usr/bin/env python3
"""Tests pieza 120: banquillo tardio WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_late_bench.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["late_shots_no_pen"]==384 and m["late_bench_goals"]==24
    assert abs(m["late_bench_xg_share"]-0.568)<0.01
    p={x["group"]:x for x in D["proxy"]}
    assert p["4–5 suplentes al 75'"]["late_xg_share_mean"]>0.55
    assert p["3 suplentes al 75'"]["late_xg_share_mean"]<0.45  # no monotono
    assert abs(m["corr_subs_on75_late_share"])<0.15
    t={x["group"]:x for x in D["timing"]}
    assert t["90+"]["sub_xg_share"]>0.6 and t["0–59"]["sub_xg_share"]<0.05
    assert D["teams"][0]["team"]=="Germany" and D["teams"][-1]["team"]=="Costa Rica"
    print("OK test_wc2022_late_bench_xg")
if __name__=="__main__": main()
