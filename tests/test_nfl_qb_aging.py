#!/usr/bin/env python3
"""Validación edad del QB NFL 2021-2026 (nflverse)."""
import json
from pathlib import Path
DATA = json.loads((Path(__file__).resolve().parents[1] / "docs/data/nfl_qb_aging.json").read_text(encoding="utf-8"))

def test_meta_coverage():
    m = DATA["meta"]
    assert m["seasons"] == list(range(2021, 2027))
    assert m["dropbacks"] > 100000 and m["dropbacks_without_birthdate"] == 0
    assert m["last_game_date"] == "2026-12-10"

def test_age_curve():
    c = {r["age"]: r for r in DATA["age_curve"]}
    assert all(r["dropbacks"] >= 200 for r in c.values())
    assert sum(r["dropbacks"] for r in c.values()) <= DATA["meta"]["dropbacks"]
    # piernas: scramble cae fuerte con la edad
    assert c[22]["scramble_rate"] > 3 * c[37]["scramble_rate"]
    # supervivencia declarada: muestra chica a los 44
    assert c[44]["dropbacks"] < c[27]["dropbacks"] / 10

def test_within_and_best_age():
    d = {r["age"]: r for r in DATA["within_qb_delta"]}
    assert d[23]["mean_delta_epa"] > 0.05  # el salto de aprendizaje
    b = DATA["best_season_age"]
    assert b["qbs_3plus_seasons"] >= 30 and 25 < b["median_best_age"] < 30
    assert DATA["trajectories"] and all(len(t["points"]) >= 4 for t in DATA["trajectories"])
    assert all(s["dropbacks"] >= 200 for s in DATA["qb_seasons"])

def test_draft_rounds():
    rounds = {r["round"]: r for r in DATA["draft_rounds"]}
    assert rounds["1"]["dropbacks"] > rounds["Sin draft"]["dropbacks"] * 5
    assert rounds["Sin draft"]["epa_per_dropback"] < 0

if __name__ == "__main__":
    for name, fn in sorted({k: v for k, v in globals().items() if k.startswith("test_")}.items()):
        fn(); print(f"PASS {name}")
    print("Todos los tests pasaron.")
