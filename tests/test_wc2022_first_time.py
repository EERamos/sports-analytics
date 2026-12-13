#!/usr/bin/env python3
"""Tests pieza 84: primer toque WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_first_time.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==64 and m["shots_non_penalty"]==1430
    assert m["technique_raw"]["Normal"]==1087 and m["first_time_raw"]=={"None":962,"True":468}
    g={x["group"]:x for x in D["by_group"]}
    assert sum(x["n"] for x in D["by_group"])==1430
    assert g["Primer toque"]["n"]==468 and g["Primer toque"]["xg_per_shot"]>g["Controlado"]["xg_per_shot"]
    assert g["Primer toque"]["conv_pct"]>g["Controlado"]["conv_pct"]
    b={x["group"]:x for x in D["by_band"]}
    assert b["xG .35+ · primer toque"]["goals"]==28 and b["xG .35+ · primer toque"]["n"]==41
    assert b["xG .35+ · primer toque"]["gmxg_per100"]>b["xG .35+ · controlado"]["gmxg_per100"]
    assert b["xG 0–.05 · primer toque"]["goals"]==2
    t={x["group"]:x for x in D["by_technique"]}
    assert t["Media volea · controlado"]["gmxg_per100"]<0
    assert D["players"][0]["player"]=="Carlos Henrique Casimiro"
    assert D["teams"][0]["team"]=="Switzerland"
    print("OK test_wc2022_first_time")
if __name__=="__main__": main()
