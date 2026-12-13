#!/usr/bin/env python3
"""Validación modelo 4º down NFL (nflverse/nflfastR)."""
import json, math
from pathlib import Path
DATA = json.loads((Path(__file__).resolve().parents[1] / "docs/data/nfl_fourth_down.json").read_text(encoding="utf-8"))

def test_meta_coverage():
    m = DATA["meta"]
    assert m["seasons"] == [2021, 2022, 2023, 2024, 2025, 2026]
    assert m["date_range"] == ["2021-09-09", "2026-12-10"]
    assert m["season_2026"]["weeks"] == [1, 14]

def test_components_sane():
    conv = DATA["components"]["conversion"]
    assert conv["logistic"]["slope_per_yard"] < 0 and conv["logistic"]["n_attempts"] > 4000
    emp = {e["ydstogo"]: e for e in conv["empirical"]}
    assert emp[1]["rate"] > 0.6 and emp[10]["rate"] < 0.3
    for e in conv["empirical"]:  # logística cerca de lo empírico
        assert abs(e["model_p"] - e["rate"]) < 0.09
    fg = DATA["components"]["field_goal"]["empirical"]
    assert fg[0]["rate"] > 0.95 and fg[-1]["rate"] < 0.6
    punt = DATA["components"]["punt_value"]
    vals = [p["value_ep"] for p in punt]
    assert vals == sorted(vals, reverse=True)  # despejar desde más atrás vale menos

def test_grid_best_is_max():
    for row in DATA["grid"]:
        assert len(row["cells"]) == 10
        for c in row["cells"]:
            best_val = max(c["go"], c["fg"], c["punt"])
            assert c[c["best"]] == best_val
            assert 0 < c["p_conv"] < 1 and 0 < c["p_fg"] < 1
    # 4ª y 1 en medio campo: ir; 4ª y 10 en campo propio profundo: despeje
    mid = next(r for r in DATA["grid"] if r["yardline_100"] == 50)
    assert mid["cells"][0]["best"] == "go"
    deep = next(r for r in DATA["grid"] if r["yardline_100"] == 85)
    assert deep["cells"][9]["best"] == "punt"

def test_behavior_headline():
    b = DATA["behavior"]["all_neutral"]
    assert b["n"] > 9000
    assert b["model_go_rate"] > 2 * b["go_rate"]  # el modelo pide ir mucho más
    assert b["go_rate_when_model_go"] > b["go_rate_when_model_kick"]
    assert 0 < b["avg_ep_left"] < 0.3
    teams = DATA["teams_2024_2026"]
    assert len(teams) == 32
    assert [t["avg_ep_left"] for t in teams] == sorted(t["avg_ep_left"] for t in teams)

if __name__ == "__main__":
    for name, fn in sorted({k: v for k, v in globals().items() if k.startswith("test_")}.items()):
        fn(); print(f"PASS {name}")
    print("Todos los tests pasaron.")
