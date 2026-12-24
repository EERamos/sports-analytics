#!/usr/bin/env python3
"""Validación del análisis NFL EPA (nflverse).
Contrasta consistencia interna del JSON y las cifras titulares publicadas.
Ejecutar: python3 tests/test_nfl_qb_epa.py"""
import json
from pathlib import Path

DATA = json.loads((Path(__file__).resolve().parents[1]
                   / "docs/data/nfl_qb_epa.json").read_text(encoding="utf-8"))


def test_meta_coverage():
    meta = DATA["meta"]
    assert meta["season"] == 2026
    assert meta["weeks_included"] == list(range(1, 16))
    # Refresco del 2026-12-24 (scripts/refresh_nfl_epa.py): semana 15 completa.
    assert meta["games"] == 224
    assert meta["last_game_date"] == "2026-12-21"


def test_qbs_consistent_and_sorted():
    qbs = DATA["qbs"]
    assert qbs and all(q["dropbacks"] >= DATA["meta"]["min_dropbacks_exported"] for q in qbs)
    epas = [q["epa_per_dropback"] for q in qbs]
    assert epas == sorted(epas, reverse=True)
    for q in qbs:
        assert abs(q["epa_per_dropback"] - round(q["epa_total"] / q["dropbacks"], 3)) < 0.002
        assert 0 <= q["success_rate"] <= 1
        assert q["attempts"] <= q["dropbacks"]
        assert q["name"] and q["team"] in q["teams"]


def test_headline_qbs():
    qualified = [q for q in DATA["qbs"] if q["dropbacks"] >= 200]
    assert qualified[0]["name"] == "Brock Purdy"
    assert qualified[0]["epa_per_dropback"] == 0.33
    assert qualified[1]["name"] == "Josh Allen"
    assert qualified[1]["epa_per_dropback"] == 0.187
    assert max(qualified, key=lambda q: q["cpoe"])["name"] == "Drake Maye"
    assert qualified[-1]["name"] == "Daniel Jones"


def test_page_text_matches_data():
    """Las cifras fijas del texto de la página deben coincidir con el JSON."""
    page = (Path(__file__).resolve().parents[1] / "docs/nfl/nfl.html").read_text(encoding="utf-8")
    qualified = [q for q in DATA["qbs"] if q["dropbacks"] >= 200]
    assert f"+{qualified[1]['epa_per_dropback']:.3f}" in page
    assert f"{DATA['meta']['games']} partidos" in page


def test_teams_and_fourth_down():
    assert len(DATA["teams"]) == 32
    for t in DATA["teams"]:
        assert abs(t["epa_diff_per_play"]
                   - round(t["off_epa_per_play"] - t["def_epa_per_play_allowed"], 3)) < 0.002
    for r in DATA["fourth_down"]:
        assert r["decisions"] == r["go"] + r["punt"] + r["field_goal"]
        assert abs(r["go_rate"] - round(r["go"] / r["decisions"], 3)) < 1e-9
        assert r["converted"] <= r["go"]


if __name__ == "__main__":
    for name, fn in sorted({k: v for k, v in globals().items()
                            if k.startswith("test_")}.items()):
        fn()
        print(f"PASS {name}")
    print("Todos los tests pasaron.")
