#!/usr/bin/env python3
"""Tests pieza 126: calibración WP NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_wp_calibration.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["games"]==1553 and m["q4_snapshots"]==1553
    assert abs(m["ece_q4_deciles"]-0.0183)<0.001
    assert m["q4_calib"]["brier"]>m["q4_calib"]["vegas_brier"]
    assert all(w["n"]==1553 and w["brier"]>w["vegas_brier"] for w in D["by_window"])
    bins={x["group"]:x for x in D["q4_bins"]}
    assert abs(bins["WP local 0–10%"]["pred_mean"]-bins["WP local 0–10%"]["actual_home"])<0.01
    assert bins["WP local 50–60%"]["pred_mean"]-bins["WP local 50–60%"]["actual_home"]>0.05
    cb={x["group"]:x for x in D["comeback"]}
    assert abs(cb["Inicio Q4 · pierde por 1–3"]["comeback_pct"]-0.3786)<0.001
    assert cb["Inicio Q4 · 22+"]["comeback_pct"]<0.01
    print("OK test_nfl_wp_calibration")
if __name__=="__main__": main()
