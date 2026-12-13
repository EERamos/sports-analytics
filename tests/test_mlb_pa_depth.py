#!/usr/bin/env python3
"""Tests pieza 179: tempo no disponible, profundidad turno (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_pa_depth.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["total_rows"]==124611 and m["columns"]==119
    assert m["tempo_like_columns"]==[]
    assert "tfs_deprecated" not in m["field_present"]
    assert "sv_id" not in m["field_present"]
    assert m["field_present"]["pitch_number"]==124611
    d={x["group"]:x for x in D["by_depth"]}
    assert d["Pitcheo 1 del turno"]["xwoba"]==0.372
    assert d["Pitcheo 1 del turno"]["xwoba"]>d["Pitcheo 4 del turno"]["xwoba"]
    assert sum(x["n"] for x in D["by_depth"])==m["bip"]
    print("OK test_mlb_pa_depth")
if __name__=="__main__": main()
