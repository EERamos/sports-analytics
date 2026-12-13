#!/usr/bin/env python3
"""Validación tenis ATP Elo/saque-resto (Sackmann, CC BY-NC-SA 4.0)."""
import json
from pathlib import Path
DATA = json.loads((Path(__file__).resolve().parents[1] / "docs/data/atp_elo.json").read_text(encoding="utf-8"))

def test_meta_and_license():
    m = DATA["meta"]
    assert "CC BY-NC-SA" in m["license"] and m["matches_used"] > 30000
    assert m["cutoff_tourney_date"] == "2026-05-25"
    assert m["elo"] == {"start": 1500.0, "k": 32.0}

def test_ranking_sorted_and_headline():
    r = DATA["ranking"]
    assert [x["elo"] for x in r] == sorted((x["elo"] for x in r), reverse=True)
    assert r[0]["name"] == "Jannik Sinner" and r[0]["elo"] > 2200
    assert r[1]["name"] == "Carlos Alcaraz"
    assert r[0]["elo"] - r[1]["elo"] > 50

def test_serve_return_consistent():
    sr = DATA["serve_return"]
    assert sr and all(x["serve_points"] >= 800 and x["return_points"] >= 800 for x in sr)
    assert all(40 < x["serve_pct"] < 85 and 15 < x["return_pct"] < 60 for x in sr)
    sums = [x["serve_pct"] + x["return_pct"] for x in sr]
    assert sums == sorted(sums, reverse=True)
    assert sr[0]["name"] == "Jannik Sinner"  # lidera saque y resto a la vez

def test_validation_beats_ranking_baseline():
    v = DATA["validation"]
    assert v["n"] > 3000 and 0 < v["brier"] < 0.25
    assert v["favorite_accuracy"] > v["ranking_baseline_accuracy"]

if __name__ == "__main__":
    for name, fn in sorted({k: v for k, v in globals().items() if k.startswith("test_")}.items()):
        fn(); print(f"PASS {name}")
    print("Todos los tests pasaron.")
