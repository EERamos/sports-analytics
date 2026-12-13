#!/usr/bin/env python3
"""Validación de la red de pases / progresión del Mundial 2022.
Recalcula nodos, aristas y totales desde la lista pase a pase del JSON.
Ejecutar: python3 tests/test_wc2022_pass_network.py"""
import json
from collections import Counter
from pathlib import Path

DATA = json.loads((Path(__file__).resolve().parents[1]
                   / "docs/data/wc2022_pass_network.json").read_text(encoding="utf-8"))


def test_final_passes_valid():
    passes = DATA["final"]["passes"]
    assert len(passes) == 994, len(passes)
    for p in passes:
        assert p["period"] in (1, 2, 3, 4)
        assert 0 <= p["x"] <= 120 and 0 <= p["end_x"] <= 120
        assert 0 <= p["y"] <= 80 and 0 <= p["end_y"] <= 80
        if p["progressive"]:
            assert p["open_play"] and p["end_x"] - p["x"] >= 10, p


def test_network_recomputed():
    for team in ("Argentina", "France"):
        tp = [p for p in DATA["final"]["passes"] if p["team"] == team]
        net = DATA["final"]["network"][team]
        assert net["completed_passes"] == len(tp)
        made = Counter(p["player"] for p in tp)
        received = Counter(p["recipient"] for p in tp)
        for node in net["nodes"]:
            assert node["passes_made"] == made[node["player"]]
            assert node["passes_received"] == received[node["player"]]
            pts = ([(p["x"], p["y"]) for p in tp if p["player"] == node["player"]]
                   + [(p["end_x"], p["end_y"]) for p in tp if p["recipient"] == node["player"]])
            assert abs(node["avg_x"] - round(sum(a for a, _ in pts) / len(pts), 2)) < 1e-9
        pairs = Counter((p["player"], p["recipient"]) for p in tp)
        assert net["top_pair"]["passes"] == pairs.most_common(1)[0][1]
        assert sum(e["passes"] for e in net["edges"]) == len(tp)


def test_known_final_totals():
    prog = DATA["final"]["progression"]
    assert prog["Argentina"]["passes_completed"] == 560
    assert prog["France"]["passes_completed"] == 434
    assert prog["Argentina"]["progressive_passes"] == 155
    assert prog["France"]["progressive_carries"] == 58


def test_tournament_consistent():
    rows = DATA["tournament"]["by_match"]
    assert len(rows) == 14  # 7 por equipo, final compartida
    for team, totals in DATA["tournament"]["team_totals"].items():
        mine = [r for r in rows if r["team"] == team]
        assert totals["matches"] == len(mine) == 7
        assert totals["passes_completed"] == sum(r["passes_completed"] for r in mine)
        assert totals["progressive_actions"] == (
            totals["progressive_passes"] + totals["progressive_carries"])
    for p in DATA["tournament"]["players"]:
        assert p["progressive_actions"] == p["progressive_passes"] + p["progressive_carries"]
        assert 1 <= p["matches"] <= 7


if __name__ == "__main__":
    for name, fn in sorted({k: v for k, v in globals().items()
                            if k.startswith("test_")}.items()):
        fn()
        print(f"PASS {name}")
    print("Todos los tests pasaron.")
