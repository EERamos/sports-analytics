#!/usr/bin/env python3
"""Tests pieza 132: portería a cero/xGA WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_clean_sheets.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==64 and m["team_matches"]==128
    o=m["overall"]; assert o["clean_sheets"]==40 and o["ga"]==172
    assert abs(o["cs_pct"]-0.3125)<0.001 and abs(o["exp_cs"]-49.18)<0.05
    assert len(m["gk_subs"])==2
    bands={x["group"]:x for x in D["bands"]}
    assert bands["xGA <0.5"]["clean_sheets"]==15 and bands["xGA 2.0+"]["clean_sheets"]==3
    assert sum(x["n"] for x in D["bands"])==128
    st={x["group"]:x for x in D["by_stage"]}
    assert st["Grupos"]["clean_sheets"]==34 and st["Eliminatoria"]["clean_sheets"]==6
    assert D["gks"][0]["gk"]=="Thibaut Courtois" and abs(D["gks"][0]["overperf"]-2.23)<0.05
    assert D["top_cs_xga"][0]["team"]=="Belgium" and D["top_cs_xga"][0]["xga"]>2.5
    print("OK test_wc2022_clean_sheets")
if __name__=="__main__": main()
