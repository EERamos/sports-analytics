#!/usr/bin/env python3
"""Tests pieza 221: huella ATP por tamaño de cuadro (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_draw_size_cohorts.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches_hard"]==15884
    assert sum(m["matches_by_draw_size"].values())==15884
    rows={x["cohort"]:x for x in D["league"]}
    assert rows["24_32"]["hold_pct"]==0.8083 and rows["96_128"]["hold_pct"]==0.7953
    assert rows["le16"]["hold_pct"]==0.793
    exact={x["draw_size"]:x for x in D["by_exact_draw"]}
    assert exact[128]["hold_pct"]==0.7925 and exact[128]["matches_draw"]==4100
    assert exact[4]["hold_pct"]==0.7745
    g=next(x for x in D["gaps"] if x["cohort"]=="96_128" and x["key"]=="hold_pct")
    assert g["gap_pp"]==-1.3
    sg={(x["surface"],x["key"]):x["gap_pp"] for x in D["surface_gaps"]}
    assert sg[("Clay","hold_pct")]==0.47 and sg[("Grass","hold_pct")]==-1.18
    print("OK test_atp_style_draw_size_cohorts")
if __name__=="__main__": main()
