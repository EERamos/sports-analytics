#!/usr/bin/env python3
"""Validación clutch ATP (Sackmann, CC BY-NC-SA 4.0)."""
import json
from pathlib import Path
D = json.loads((Path(__file__).resolve().parents[1] / "docs/data/atp_clutch.json").read_text(encoding="utf-8"))

def test_coverage():
    assert D["meta"]["matches"] == 31860
    assert D["meta"]["cutoff_tourney_date"] == "20260525"
    assert D["meta"]["tiebreak_sets"] > 15000
    assert abs(D["meta"]["league"]["tb_pct"] - 0.5) < 0.01
    assert 0.60 < D["meta"]["league"]["bp_save_pct"] < 0.62

def test_headlines():
    tb = D["tiebreak_ranking_min60"]
    assert tb[0]["player"] == "Novak Djokovic" and tb[0]["tb_pct"] > 0.66
    assert all(p["tb"] >= 60 for p in tb)
    dec = D["deciding_ranking_min40"]
    assert dec[0]["player"] == "Carlos Alcaraz" and dec[0]["dec_pct"] > 0.70
    bp = D["bp_save_ranking_min300"]
    assert bp[0]["player"] == "Ivo Karlovic" and abs(bp[0]["bp_delta"]) < 0.01

def test_delta_and_persistence():
    for p in D["bp_delta_ranking_min500"]:
        assert p["bp_faced"] >= 500
        assert abs(p["bp_save_pct"] - p["serve_pct"] - p["bp_delta"]) < 0.002
    s = D["meta"]["split_half"]
    assert s["deciding_pct"]["corr"] > s["tiebreak_pct"]["corr"]
    assert all(0 <= s[k]["corr"] < 0.5 for k in s)

if __name__ == "__main__":
    for name, fn in sorted({k: v for k, v in globals().items() if k.startswith("test_")}.items()):
        fn(); print(f"PASS {name}")
    print("Todos los tests pasaron.")
