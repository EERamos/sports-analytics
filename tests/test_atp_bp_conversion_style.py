#!/usr/bin/env python3
"""Tests pieza 157: conversión BP por estilo del restador ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_bp_conversion_style.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["overall"]["break_points"]==367118
    assert abs(m["height_coverage"]-0.9924)<0.001
    h={x["group"]:x for x in D["by_height"]}
    assert h["Bajo (<185 cm)"]["conversion_pct"]>h["Alto (193+ cm)"]["conversion_pct"]
    q={x["group"]:x for x in D["by_style_quartile"]}
    assert q["Q4 resto 2º fuerte"]["conversion_pct"]>q["Q1 resto 2º débil"]["conversion_pct"]
    assert D["players"][0]["name"]=="Nick Kyrgios"
    print("OK test_atp_bp_conversion_style")
if __name__=="__main__": main()
