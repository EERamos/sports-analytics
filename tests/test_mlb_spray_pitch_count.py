#!/usr/bin/env python3
"""Tests pieza 139: spray por lanzamiento/conteo MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_spray_pitch_count.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==123129
    fam={x["group"]:x for x in D["by_family"]}
    assert abs(fam["Cambio"]["pull_pct"]-0.5539)<0.001
    assert abs(fam["Recta"]["pull_pct"]-0.3814)<0.001
    t={x["pitch_type"]:x for x in D["by_type"]}
    assert t["FF"]["pull_angle_mean"]<0 and t["FS"]["pull_pct"]>0.57
    cg={x["group"]:x for x in D["by_count_group"]}
    assert cg["Dos strikes"]["pull_pct"]<cg["Ventaja bateador (3-0/3-1)"]["pull_pct"]
    assert abs(m["persistence_batter"]["pull_pct_r"]-0.681)<0.01
    assert "Schwarber" in D["batters"][0]["name"]
    print("OK test_mlb_spray_pitch_count")
if __name__=="__main__": main()
