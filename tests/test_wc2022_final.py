#!/usr/bin/env python3
"""Validación independiente del análisis de la final 2022.
Recalcula los totales desde docs/data/wc2022_final.json y los contrasta
con el resumen exportado y con el marcador conocido (3-3, tanda 4-2).
Ejecutar: python3 tests/test_wc2022_final.py  (o pytest si está instalado)
"""
import json
from pathlib import Path

DATA = json.loads((Path(__file__).resolve().parents[1] / "docs/data/wc2022_final.json")
                  .read_text(encoding="utf-8"))


def test_shots_present_and_valid():
    shots = DATA["shots"]
    assert len(shots) > 0
    for s in shots:
        assert 0.0 <= s["xg"] <= 1.0, s
        assert 0.0 <= s["x"] <= 120.0 and 0.0 <= s["y"] <= 80.0, s
        assert s["period"] in (1, 2, 3, 4), "la tanda (periodo 5) no entra en tiros"


def test_goals_match_known_score():
    goals = {t: sum(s["goal"] for s in DATA["shots"] if s["team"] == t)
             for t in ("Argentina", "France")}
    assert goals == {"Argentina": 3, "France": 3}, goals
    assert DATA["meta"]["home_score"] == 3 and DATA["meta"]["away_score"] == 3
    shootout = {t: sum(s["goal"] for s in DATA["shootout"] if s["team"] == t)
                for t in ("Argentina", "France")}
    assert shootout == {"Argentina": 4, "France": 2}, shootout


def test_summary_recomputed_independently():
    for team, summ in DATA["summary"]["teams"].items():
        t = [s for s in DATA["shots"] if s["team"] == team]
        assert summ["shots"] == len(t)
        assert abs(summ["xg"] - round(sum(s["xg"] for s in t), 3)) < 1e-9
        assert summ["goals"] == sum(s["goal"] for s in t)
        assert summ["penalties"] == sum(s["penalty"] for s in t)
        op = [s for s in t if not s["penalty"]]
        assert abs(summ["open_play_xg"] - round(sum(s["xg"] for s in op), 3)) < 1e-9


def test_top_shooters_consistent():
    for p in DATA["summary"]["top_shooters"]:
        mine = [s for s in DATA["shots"] if s["player"] == p["player"]]
        assert p["shots"] == len(mine)
        assert abs(p["xg"] - round(sum(s["xg"] for s in mine), 3)) < 1e-9


if __name__ == "__main__":
    for name, fn in sorted({k: v for k, v in globals().items()
                            if k.startswith("test_")}.items()):
        fn()
        print(f"PASS {name}")
    print("Todos los tests pasaron.")
