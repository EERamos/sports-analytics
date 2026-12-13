#!/usr/bin/env python3
"""Tests pieza 135: ángulo por tipo de lanzamiento MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_launch_angle_pitch.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["bip"]==122775
    by={x["pitch_type"]:x for x in D["by_type"]}
    assert by["FF"]["la_mean"]>19 and by["SI"]["la_mean"]<7
    assert by["FF"]["la_mean"]-by["SI"]["la_mean"]>13
    fam={x["group"]:x for x in D["by_family"]}
    assert fam["Cambio"]["la_mean"]<fam["Recta"]["la_mean"]
    assert fam["Cambio"]["xwoba"]<fam["Rompiente"]["xwoba"]<fam["Recta"]["xwoba"]
    assert m["persistence"]["pitchers"]==135 and m["persistence"]["la_r"]>0.6
    assert all(x["n"]>=500 for x in D["by_type"])
    print("OK test_mlb_launch_angle_pitch")
if __name__=="__main__": main()
