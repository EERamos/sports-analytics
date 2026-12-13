#!/usr/bin/env python3
"""Tests pieza 233: huella ATP por nivel (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_level_cohorts.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches_total"]==27055 and "quarter_rejected" in m
    assert sum(x["matches_real"] for x in D["by_level"])==27055
    lv={x["level"]:x for x in D["by_level"]}
    assert lv["G"]["hold_pct"]==0.7932 and lv["M"]["hold_pct"]==0.7932
    assert lv["D"]["hold_pct"]==0.7718 and lv["F"]["matches_real"]==222
    c={x["key"]:x for x in D["correlations"]}
    assert c["hold"]["r"]==0.823 and c["hold"]["players"]==215
    print("OK test_atp_style_level_cohorts")
if __name__=="__main__": main()
