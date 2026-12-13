#!/usr/bin/env python3
"""Validación arsenal/whiff MLB 2026 (Baseball Savant/Statcast)."""
import json
from pathlib import Path
D = json.loads((Path(__file__).resolve().parents[1] / "docs/data/mlb_pitch_arsenal.json").read_text(encoding="utf-8"))

def test_coverage():
    assert D["meta"]["total_pitches"] == 711586
    assert D["meta"]["rows_pitcher_pitch"] == 3738
    assert sum(x["pitches"] for x in D["league_by_pitch"]) == 711586
    assert abs(sum(x["share_pct"] for x in D["league_by_pitch"]) - 100) < 0.6

def test_headlines():
    w = D["whiff_ranking_min300"][0]
    assert w["pitcher"] == "Mason Miller" and w["pitch_name"] == "Slider"
    assert w["whiff_pct"] > 55 and w["pitches"] >= 300
    league = {x["pitch_name"]: x for x in D["league_by_pitch"]}
    assert league["Split-Finger"]["whiff_pct_w"] > league["Slider"]["whiff_pct_w"]
    assert league["Sinker"]["whiff_pct_w"] < 15
    assert league["4-Seam Fastball"]["share_pct"] > 30

def test_arsenal_entropy():
    assert D["meta"]["corr_entropy_runvalue_min1000"] < -0.15
    assert len(D["arsenals_min1000_all"]) == D["meta"]["qualified_pitchers_min1000"]
    top = D["arsenals_min1000_by_entropy"][0]
    assert top["pitcher"] == "Seth Lugo" and top["entropy_bits"] > 2.7
    for p in D["pitches_min300"]:
        assert p["pitches"] >= 300

if __name__ == "__main__":
    for name, fn in sorted({k: v for k, v in globals().items() if k.startswith("test_")}.items()):
        fn(); print(f"PASS {name}")
    print("Todos los tests pasaron.")
