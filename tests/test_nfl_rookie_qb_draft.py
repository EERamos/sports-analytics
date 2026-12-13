#!/usr/bin/env python3
"""Tests pieza 66: QB novato/draft (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_rookie_qb_draft.json").read_text(encoding="utf-8"))
def main():
    assert "cohortes 2021-2026" in D["meta"]["limit_label"]
    g={(x["capital"],x["career"]):x for x in D["groups"]}
    assert g[("Pick 11–32","Año 1")]["epa_per_db"]>g[("Pick 1–10","Año 1")]["epa_per_db"]
    assert g[("Pick 1–10","Años 1–3")]["epa_per_db"]>g[("Pick 106+","Años 1–3")]["epa_per_db"]>g[("No drafteado","Años 1–3")]["epa_per_db"]
    s={x["capital"]:x for x in D["survival"]}
    assert s["Pick 1–10"]["share_50db_y3"]>0.6>s["Pick 106+"]["share_50db_y3"]
    assert s["No drafteado"]["share_50db_y3"]==0
    assert D["spearman_pick_epa"]<-0.25 and D["spearman_n"]==28
    assert D["qbs"][0]["player"]=="Brock Purdy" and D["qbs"][0]["pick"]==262
    print("OK test_nfl_rookie_qb_draft")
if __name__=="__main__": main()
