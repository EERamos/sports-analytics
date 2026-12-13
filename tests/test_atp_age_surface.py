#!/usr/bin/env python3
"""Validación edad/superficie ATP (Sackmann, CC BY-NC-SA 4.0)."""
import json
from pathlib import Path
DATA = json.loads((Path(__file__).resolve().parents[1] / "docs/data/atp_age_surface.json").read_text(encoding="utf-8"))

def test_meta():
    m = DATA["meta"]
    assert "CC BY-NC-SA" in m["license"] and m["matches_used"] > 30000
    assert m["cutoff_tourney_date"] == "2026-05-25"

def test_age_curve_shape():
    c = {r["age"]: r for r in DATA["age_curve"]}
    assert all(r["player_matches"] >= 100 for r in c.values())
    # jóvenes rinden sobre su Elo; veteranos, por debajo
    assert c[18]["residual_per_match"] > 0.05
    assert c[36]["residual_per_match"] < -0.03
    # el resto cae con la edad; el saque no
    assert c[38]["return_pct"] < c[24]["return_pct"] - 1
    assert c[38]["serve_pct"] > c[24]["serve_pct"]
    # supervivencia: pocos jugadores a los 38, Elo medio alto
    assert c[38]["players"] < c[27]["players"] / 5
    assert c[38]["mean_pre_elo"] > c[27]["mean_pre_elo"]

def test_peak_and_specialists():
    p = DATA["peak_age"]
    assert p["players_200plus"] >= 100 and 26 < p["median_age"] < 30
    assert DATA["peak_players"][0]["name"] == "Jannik Sinner"
    clay = DATA["specialists"]["Clay"]
    assert clay["top"][0]["name"] == "Luciano Darderi"
    assert clay["bottom"][0]["name"] == "Adrian Mannarino"
    hard = DATA["specialists"]["Hard"]
    assert hard["bottom"][0]["name"] == "Luciano Darderi"  # el espejo
    for s in DATA["specialists"].values():
        assert all(r["matches_surface"] >= 40 for r in s["top"] + s["bottom"])

if __name__ == "__main__":
    for name, fn in sorted({k: v for k, v in globals().items() if k.startswith("test_")}.items()):
        fn(); print(f"PASS {name}")
    print("Todos los tests pasaron.")
