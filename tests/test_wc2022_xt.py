#!/usr/bin/env python3
"""Validación xT Mundial 2022 (StatsBomb open data, no comercial)."""
import json
from pathlib import Path
DATA = json.loads((Path(__file__).resolve().parents[1] / "docs/data/wc2022_xt.json").read_text(encoding="utf-8"))

def test_meta_coverage():
    m = DATA["meta"]
    assert m["matches"] == 64 and m["grid"] == {"cols": 16, "rows": 12, "cell_w": 7.5, "cell_h": 6.667}
    assert m["shots_excl_penalties"] == 1430 and m["goals_excl_penalties"] == 152
    assert m["moves_completed_passes_carries"] > 100000

def test_grid_shape_and_gradient():
    g = DATA["grid_xt"]
    assert len(g) == 12 and all(len(row) == 16 for row in g)
    assert all(0 <= v <= 1 for row in g for v in row)
    cm = DATA["column_means"]
    assert cm[0] < 0.01 and cm[-1] > 0.05  # gradiente real, no plano
    assert cm == sorted(cm)  # media por columna creciente hacia portería
    # celda central frente a portería >> celda propia
    assert g[6][15] > 0.25 and g[6][0] < 0.02

def test_counts_consistent():
    shots = sum(c["shots"] for row in DATA["grid_counts"] for c in row)
    goals = sum(c["goals"] for row in DATA["grid_counts"] for c in row)
    moves = sum(c["moves"] for row in DATA["grid_counts"] for c in row)
    assert shots == DATA["meta"]["shots_excl_penalties"]
    assert goals == DATA["meta"]["goals_excl_penalties"]
    assert moves == DATA["meta"]["moves_completed_passes_carries"]
    for row in DATA["grid_counts"]:
        for c in row:
            assert c["p_shot"] + c["p_move"] <= 1.001  # resto = pérdida

def test_teams_players_final():
    teams = DATA["teams"]
    assert len(teams) == 32
    assert [t["xt_positive_per_match"] for t in teams] == sorted(
        (t["xt_positive_per_match"] for t in teams), reverse=True)
    assert teams[0]["team"] == "Germany"
    players = DATA["players"]
    assert all(p["moves"] >= 200 for p in players)
    assert players[0]["player"] == "Antoine Griezmann"
    f = DATA["final"]
    assert f["Argentina"]["xt_positive"] > f["France"]["xt_positive"]

if __name__ == "__main__":
    for name, fn in sorted({k: v for k, v in globals().items() if k.startswith("test_")}.items()):
        fn(); print(f"PASS {name}")
    print("Todos los tests pasaron.")
