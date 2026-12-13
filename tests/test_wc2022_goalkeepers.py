#!/usr/bin/env python3
"""Validación porteros/PSxG WC2022 (StatsBomb open data, no comercial)."""
import json
from pathlib import Path
D = json.loads((Path(__file__).resolve().parents[1] / "docs/data/wc2022_goalkeepers.json").read_text(encoding="utf-8"))

def test_coverage():
    assert D["meta"]["matches"] == 64
    assert D["meta"]["on_target_nonpen_with_gk"] == 486
    assert D["meta"]["goals_nonpen_on_target"] == 152
    assert len(D["shots"]) == 486
    assert sum(s["goal"] for s in D["shots"]) == 152
    assert D["meta"]["penalties_in_match"] == 23 and D["meta"]["penalty_goals"] == 17

def test_model_validation_beats_baselines():
    v = D["meta"]["validation_5fold_by_match"]
    assert v["psxg_brier_logloss"][0] < v["xg_only_brier_logloss"][0] < v["base_rate_brier_logloss"][0]
    assert v["psxg_brier_logloss"][0] > 0.09  # sin fuga: no demasiado bueno
    coef = dict(zip(D["meta"]["features"], D["meta"]["coef_standardized"]))
    assert coef["abs_y_center"] > 0 and coef["logit_xg"] > 0

def test_keepers_consistent_and_headlines():
    ks = D["keepers_by_goals_prevented"]
    assert [k["goals_prevented"] for k in ks] == sorted((k["goals_prevented"] for k in ks), reverse=True)
    assert "Livaković" in ks[0]["gk"] and ks[0]["goals_prevented"] > 2
    for k in ks:
        assert abs(k["psxg_faced"] - k["goals_conceded"] - k["goals_prevented"]) < 0.02
        assert k["saves"] + k["goals_conceded"] == k["on_target_faced"]
    assert sum(k["on_target_faced"] for k in ks) == 486
    dibu = next(k for k in ks if "Martínez" in k["gk"])
    assert dibu["goals_prevented"] < -1  # sin penales, declarado

if __name__ == "__main__":
    for name, fn in sorted({k: v for k, v in globals().items() if k.startswith("test_")}.items()):
        fn(); print(f"PASS {name}")
    print("Todos los tests pasaron.")
