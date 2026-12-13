#!/usr/bin/env python3
"""Tests pieza 229: huella ATP por mes de inicio declarado (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_month_cohorts.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches_total"]==27055 and "inicio DECLARADA" in m["month_definition"]
    assert sum(x["matches_real"] for x in D["by_month"])==27055
    mo={x["label"]:x for x in D["by_month"]}
    assert mo["Jun"]["hold_pct"]==0.8366 and mo["Jun"]["grass_share"]==1.0
    assert mo["Abr"]["hold_pct"]==0.7582 and mo["Dic"]["matches_real"]==200
    c={x["key"]:x for x in D["correlations"]}
    assert c["clay_share_vs_hold_pct"]["r"]==-0.772 and c["ace"]["r"]==0.973
    print("OK test_atp_style_month_cohorts")
if __name__=="__main__": main()
