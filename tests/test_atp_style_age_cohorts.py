#!/usr/bin/env python3
"""Tests pieza 189: huella ATP por cohorte de edad (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_age_cohorts.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==15882 and "2026-05-25" in m["source"]
    a={x["cohort"]:x for x in D["league"]}
    assert a["33+"]["ace_pct"]==0.0933 and a["33+"]["return_won_pct"]==0.354
    assert a["<21"]["hold_pct"]==min(x["hold_pct"] for x in D["league"])
    assert a["33+"]["ace_pct"]>a["21–24"]["ace_pct"]>a["<21"]["ace_pct"]
    assert len(D["players"])==19
    assert D["players"][0]["name"]=="Yoshihito Nishioka" and D["players"][0]["return_gap_pp"]==-5.28
    print("OK test_atp_style_age_cohorts")
if __name__=="__main__": main()
