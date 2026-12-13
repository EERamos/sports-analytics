#!/usr/bin/env python3
"""Tests pieza 19: cuota de targets WR NFL (JSON generado, sin red)."""
import json
from pathlib import Path

D = json.loads((Path(__file__).resolve().parents[1] / "docs/data/nfl_wr_target_share.json")
               .read_text(encoding="utf-8"))

def main():
    assert D["meta"]["weeks_2026"] == list(range(1, 15))
    assert D["league_wr"]["targets"] == 58573
    assert abs(D["league_wr"]["epa_per_target"] - 0.180) < 0.005
    assert abs(D["wr_share_of_targets"] - 0.591) < 0.005
    depth = {r["bucket"]: r for r in D["by_depth"]}
    assert sum(r["targets"] for r in depth.values()) == 58573
    assert depth["Profundo (20+)"]["epa_per_target"] > depth["Detrás de la línea (<0)"]["epa_per_target"]
    assert depth["Detrás de la línea (<0)"]["epa_per_target"] < 0
    top = D["seasons_min80"][0]
    assert top["player"] == "J.Smith-Njigba" and top["season"] == 2026
    assert abs(top["target_share"] - 0.36) < 0.005
    assert all(s["targets"] >= 80 for s in D["seasons_min80"])
    assert all(s["targets"] >= 300 for s in D["career_min300"])
    assert D["career_min300"][0]["player"] == "T.Higgins"
    p = D["persistence"]
    assert p["pairs"] == 153 and p["target_share_r"] > p["epa_per_target_r"] > 0
    assert D["concentration_corr"]["team_seasons"] == 192
    print("OK test_nfl_wr_target_share")

if __name__ == "__main__":
    main()
