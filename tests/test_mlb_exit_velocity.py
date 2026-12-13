#!/usr/bin/env python3
"""Validación del análisis MLB exit velocity (Statcast).
Contrasta que los tramos suman el total y las cifras titulares publicadas.
Ejecutar: python3 tests/test_mlb_exit_velocity.py"""
import json
from pathlib import Path

DATA = json.loads((Path(__file__).resolve().parents[1]
                   / "docs/data/mlb_exit_velocity.json").read_text(encoding="utf-8"))


def test_meta_and_total():
    assert DATA["meta"]["season"] == 2026
    assert DATA["meta"]["first_game_date"] == "2026-03-25"
    assert DATA["meta"]["last_game_date"] == "2026-09-27"
    assert DATA["total"]["bbe"] == 123430
    assert DATA["max_ev"]["ev"] == 119.0


def test_ev_bins_sum_to_total():
    bins = DATA["ev_bins"]
    assert sum(b["bbe"] for b in bins) == DATA["total"]["bbe"]
    assert sum(b["hits"] for b in bins) == DATA["total"]["hits"]
    assert sum(b["hr"] for b in bins) == DATA["total"]["hr"]
    for b in bins:
        assert abs(b["ba_bip"] - round(b["hits"] / b["ab_bip"], 3)) < 1e-9
        assert abs(b["slg_bip"] - round(b["total_bases"] / b["ab_bip"], 3)) < 1e-9
    # El escalón publicado: 100-105 mph batea mucho más que 90-95.
    by_label = {b["label"]: b for b in bins}
    assert by_label["100–105"]["slg_bip"] > 3 * by_label["90–95"]["slg_bip"]


def test_angle_bins_are_hard_hit_subset():
    angle = DATA["angle_bins_hard_hit"]
    assert sum(b["bbe"] for b in angle) <= DATA["total"]["hard_hit"]
    by_label = {b["label"]: b for b in angle}
    assert by_label["25–35°"]["hr_rate"] > 0.4
    assert by_label["<0°"]["slg_bip"] < 0.3


def test_players_consistent():
    players = DATA["players"]
    assert players and all(p["bbe"] >= DATA["meta"]["min_bbe_exported"] for p in players)
    avgs = [p["avg_ev"] for p in players]
    assert avgs == sorted(avgs, reverse=True)
    qualified = [p for p in players if p["bbe"] >= 250]
    assert qualified[0]["name"] == "James Wood" and qualified[0]["avg_ev"] == 95.4
    for p in players:
        assert p["max_ev"] >= p["avg_ev"]
        assert 0 <= p["hard_hit_pct"] <= 100 and 0 <= p["barrel_pct"] <= 100


if __name__ == "__main__":
    for name, fn in sorted({k: v for k, v in globals().items()
                            if k.startswith("test_")}.items()):
        fn()
        print(f"PASS {name}")
    print("Todos los tests pasaron.")
