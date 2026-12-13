#!/usr/bin/env python3
"""Tests pieza 156: tiros lejanos distancia x ángulo WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_long_shots.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["shots"]==1430 and m["penalties_excluded"]==23 and m["period5_shots"]==41
    assert m["long_shots"]==700
    d={x["group"]:x for x in D["by_distance"]}
    assert sum(x["n"] for x in D["by_distance"])==1430
    assert d["6–12 yd"]["xg_per_shot"]>d["18–25 yd"]["xg_per_shot"]>d["25+ yd"]["xg_per_shot"]
    c={x["group"]:x for x in D["distance_x_angle"]}
    assert c["18–25 yd · Ángulo 20–35°"]["xg_per_shot"]>c["18–25 yd · Ángulo 10–20°"]["xg_per_shot"]
    assert D["teams"][0]["name"]=="Wales"
    print("OK test_wc2022_long_shots")
if __name__=="__main__": main()
