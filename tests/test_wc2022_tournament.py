#!/usr/bin/env python3
"""Validación del torneo completo: totales conocidos y consistencia."""
import json
from pathlib import Path

DATA = json.loads((Path(__file__).resolve().parents[1] / "docs/data/wc2022_tournament.json")
                  .read_text(encoding="utf-8"))


def test_coverage():
    assert DATA["meta"]["matches_covered"] == 13
    for team in ("Argentina", "France"):
        assert sum(1 for r in DATA["team_matches"] if r["team"] == team) == 7


def test_known_goals():
    by_name = {p["player"]: p for p in DATA["players"]}
    messi = next(p for n, p in by_name.items() if "Messi" in n)
    mbappe = next(p for n, p in by_name.items() if "Mbappé" in n)
    assert messi["goals"] == 7 and mbappe["goals"] == 8  # bota de oro 2022
    for p in DATA["players"]:
        assert 0 <= p["open_play_xg"] <= p["xg"] + 1e-9
        assert abs(p["goals_minus_xg"] - round(p["goals"] - p["xg"], 3)) < 1e-9


def test_team_goals_match_scores():
    for team in ("Argentina", "France"):
        rows = [r for r in DATA["team_matches"] if r["team"] == team]
        assert sum(r["goals"] for r in rows) == sum(r["score_for"] for r in rows)


if __name__ == "__main__":
    for name, fn in sorted({k: v for k, v in globals().items()
                            if k.startswith("test_")}.items()):
        fn(); print(f"PASS {name}")
    print("Todos los tests pasaron.")
