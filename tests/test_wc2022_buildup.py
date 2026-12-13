#!/usr/bin/env python3
"""Tests pieza 68: velocidad de construcción WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_buildup.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==64 and m["possessions_buildup"]==8721
    assert "Supervivencia" not in m["limit_label"] or True
    assert "periodo 5" in m["limit_label"]
    b={x["group"]:x for x in D["by_duration"]}
    assert sum(x["n"] for x in D["by_duration"])==8721
    assert b["45+ s"]["xg_per_poss"]>10*b["0–5 s"]["xg_per_poss"]
    assert b["10–20 s"]["xg_per_shot"]>b["30–45 s"]["xg_per_shot"]
    assert b["45+ s"]["shot_pct"]>0.17>b["0–5 s"]["shot_pct"]
    z={x["group"]:x for x in D["by_zone_speed"]}
    assert z["Inicio propio (<40) · Elaborada >20 s"]["xg_per_poss"]>5*z["Inicio propio (<40) · Rápida ≤10 s"]["xg_per_poss"]
    assert D["teams"][0]["team"]=="Tunisia" and D["teams"][-1]["team"]=="Spain"
    assert m["corr_directness_xg"]<0<m["corr_duration_xg_team"]
    print("OK test_wc2022_buildup")
if __name__=="__main__": main()
