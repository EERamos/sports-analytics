#!/usr/bin/env python3
"""Tests pieza 76: tipos de pase clave WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_shot_assists.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==64 and m["shots_non_penalty"]==1430
    assert m["shots_with_key_pass"]==1039 and m["overlap"]["cut_back+cross"]==87
    assert "jerárquica" in m["limit_label"]
    t={x["group"]:x for x in D["by_type"]}
    assert sum(x["n"] for x in D["by_type"])==1430
    assert t["Pase filtrado"]["xg_per_shot"]>t["Cutback"]["xg_per_shot"]>t["Centro"]["xg_per_shot"]>t["Otro pase clave"]["xg_per_shot"]
    assert t["Cutback"]["first_time_pct"]>0.9
    d={x["group"]:x for x in D["denominator"]}
    assert d["Pase filtrado"]["xg_per_100_passes"]>d["Centro"]["xg_per_100_passes"]
    h={x["group"]:x for x in D["by_height"]}
    assert h["Centro · Ground Pass"]["xg_per_shot"]>h["Centro · High Pass"]["xg_per_shot"]
    assert D["players"][0]["player"]=="Antoine Griezmann"
    print("OK test_wc2022_shot_assists")
if __name__=="__main__": main()
