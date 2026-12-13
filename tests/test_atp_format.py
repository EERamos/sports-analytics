#!/usr/bin/env python3
"""Tests pieza 77: formato Bo5 vs Bo3 ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_format.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches_eval"]==28154 and m["cutoff"]=="2026-05-25"
    assert "altitud" in m["limit_label"] and "Grand Slam" in m["limit_label"]
    f={x["group"]:x for x in D["by_format"]}
    assert f["Al mejor de 5"]["resid_per100"]>0>f["Al mejor de 3"]["resid_per100"]
    assert f["Al mejor de 5"]["n"]+f["Al mejor de 3"]["n"]==28154
    g={x["group"]:x for x in D["by_gap"]}
    assert g["Brecha 100–200 · Bo5"]["resid_per100"]>3
    assert g["Brecha 100–200 · Bo3"]["resid_per100"]<-3
    th=D["theory"]; assert th["theory_bo5_pct"]>th["observed_pct"]>th["elo_expected_pct"]
    dec={x["group"]:x for x in D["deciding"]}
    assert dec["Bo5"]["fav_win_deciding_pct"]<dec["Bo5"]["fav_expected_deciding_pct"]
    assert D["players"][0]["player"]=="Matteo Berrettini"
    print("OK test_atp_format")
if __name__=="__main__": main()
