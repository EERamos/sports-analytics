#!/usr/bin/env python3
"""Validación edad del RB (nflverse)."""
import json
from pathlib import Path
D = json.loads((Path(__file__).resolve().parents[1] / "docs/data/nfl_rb_aging.json").read_text(encoding="utf-8"))

def test_coverage():
    assert D["meta"]["rb_carries"] == 67997
    assert D["meta"]["excluded_non_rb_rushes"]["QB"] > 10000
    assert sum(a["carries"] for a in D["age_curve"]) <= 67997

def test_age_cliff_and_best():
    by_age = {a["age"]: a for a in D["age_curve"]}
    assert by_age[28]["epa_per_carry"] < by_age[27]["epa_per_carry"] - 0.02
    assert by_age[32]["epa_per_carry"] < by_age[27]["epa_per_carry"]
    assert by_age[28]["explosive_rate"] < by_age[22]["explosive_rate"]
    assert 24 < D["meta"]["median_age_best_season_min3"] < 27
    best = D["best_seasons"][0]
    assert best["player"] == "Jahmyr Gibbs" and best["season"] == 2024
    assert all(s["carries"] >= 150 for s in D["seasons_min150"])

def test_within_and_load():
    d = {x["age"]: x for x in D["within_rb_delta"]}
    assert d[23]["mean_delta_epa"] < -0.05
    assert d[28]["mean_delta_epa"] < 0
    assert D["meta"]["corr_prior_carries_vs_epa"] > 0  # selección, declarado

if __name__ == "__main__":
    for name, fn in sorted({k: v for k, v in globals().items() if k.startswith("test_")}.items()):
        fn(); print(f"PASS {name}")
    print("Todos los tests pasaron.")
