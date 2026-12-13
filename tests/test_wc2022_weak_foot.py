#!/usr/bin/env python3
"""Tests pieza 80: pie débil WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_weak_foot.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==64 and m["shots_non_penalty"]==1430
    assert m["shot_body_part"]["Head"]==252 and "proxy" in m["limit_label"]
    g={x["group"]:x for x in D["by_group"]}
    assert sum(x["n"] for x in D["by_group"])==1430
    assert g["Pie débil"]["n"]==218 and g["Pie dominante"]["n"]==790
    assert g["Pie débil"]["xg_per_shot"]>g["Pie dominante"]["xg_per_shot"]
    assert g["Pie débil"]["gmxg_per100"]>g["Pie dominante"]["gmxg_per100"]>0
    b={x["group"]:x for x in D["by_band"]}
    assert b["xG 0–.05 · débil"]["goals"]==0 and b["xG 0–.05 · débil"]["n"]==87
    assert b["xG .10–.20 · débil"]["gmxg_per100"]>b["xG .10–.20 · dominante"]["gmxg_per100"]
    assert all(x["weak_gmxg_per100"]>0 for x in D["sensitivity"])
    assert D["players"][0]["player"]=="Andrej Kramarić"
    assert D["teams"][0]["team"]=="United States"
    print("OK test_wc2022_weak_foot")
if __name__=="__main__": main()
