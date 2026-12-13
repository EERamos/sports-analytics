#!/usr/bin/env python3
"""Validación presión/definición WC2022 (StatsBomb open data, no comercial)."""
import json
from pathlib import Path
DATA = json.loads((Path(__file__).resolve().parents[1] / "docs/data/wc2022_pressing.json").read_text(encoding="utf-8"))

def test_coverage_and_totals():
    assert DATA["meta"]["shots_nonpen_total"] == 1430
    assert DATA["meta"]["goals_nonpen_total"] == 152
    teams = DATA["teams_by_ppda"]
    assert len(teams) == 32
    assert sum(t["matches"] for t in teams) == 128  # 64 partidos x 2
    assert sum(t["shots_nonpen"] for t in teams) == 1430
    assert sum(t["goals_nonpen"] for t in teams) == 152

def test_ppda_order_and_headlines():
    teams = DATA["teams_by_ppda"]
    assert [t["ppda"] for t in teams] == sorted(t["ppda"] for t in teams)
    assert teams[0]["team"] == "Mexico" and teams[0]["ppda"] < 9
    assert teams[-1]["team"] == "Costa Rica" and teams[-1]["ppda"] > 20
    for t in teams:  # PPDA recalculado desde conteos
        assert abs(t["opp_passes_zone"] / t["def_actions_zone"] - t["ppda"]) < 0.01
    assert DATA["meta"]["corr_ppda_xgdiff"] < -0.3
    assert DATA["meta"]["corr_ppda_completion"] > 0.7

def test_finishing_consistent():
    fin = DATA["teams_by_finishing"]
    assert fin[0]["team"] == "Netherlands" and fin[0]["goals_minus_xg"] > 4.5
    assert fin[0]["finishing_percentile_mc"] > 98
    for t in fin:
        assert abs(t["goals_nonpen"] - t["xg_nonpen"] - t["goals_minus_xg"]) < 0.02
        assert 0 <= t["finishing_percentile_mc"] <= 100
        assert t["high_recoveries_shot"] <= t["high_recoveries"]
        assert t["high_recoveries_goal"] <= t["high_recoveries_shot"]
    players = DATA["players_finishing"]
    assert all(p["shots"] >= 10 for p in players)
    assert "Mbappé" in players[0]["player"]

if __name__ == "__main__":
    for name, fn in sorted({k: v for k, v in globals().items() if k.startswith("test_")}.items()):
        fn(); print(f"PASS {name}")
    print("Todos los tests pasaron.")
