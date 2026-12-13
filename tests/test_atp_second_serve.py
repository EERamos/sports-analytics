#!/usr/bin/env python3
"""Tests pieza 18: segundo saque ATP (JSON generado, sin red)."""
import json
from pathlib import Path

D = json.loads((Path(__file__).resolve().parents[1] / "docs/data/atp_second_serve.json")
               .read_text(encoding="utf-8"))

def main():
    lg = D["league"]
    assert D["meta"]["matches"] == 30437 and D["meta"]["cutoff"] == "2026-05-17"
    assert lg["second_pts"] == 1873461
    assert abs(lg["second_won_pct"] + lg["return_vs_second_pct"] - 1) < 0.001
    assert abs(lg["second_won_pct"] - 0.5082) < 0.001
    # Superficies (sin Carpet, muestra mínima) suman casi todo
    surf = {r["surface"]: r for r in D["by_surface"]}
    assert surf["Grass"]["second_won_pct"] > surf["Clay"]["second_won_pct"]
    atk, dfn = D["attack_career_min1500"], D["defense_career_min1500"]
    assert atk[0]["player"] == "Novak Djokovic" and abs(atk[0]["return_vs_second_pct"] - 0.5551) < 0.001
    assert dfn[0]["player"] == "Roger Federer" and abs(dfn[0]["second_won_pct"] - 0.5814) < 0.001
    assert all(r["opp_second_pts"] >= 1500 for r in atk)
    assert all(r["second_pts"] >= 1500 for r in dfn)
    assert D["attack_recent365_min400"][0]["player"] == "Jannik Sinner"
    assert D["defense_recent365_min400"][0]["player"] == "Jannik Sinner"
    assert D["risk_tradeoff"]["corr_df_pct_vs_second_won"] < 0
    assert D["persistence"]["attack"]["r"] > D["persistence"]["defense"]["r"] > 0
    assert "SIN DATOS" in D["meta"]["return_position"]
    print("OK test_atp_second_serve")

if __name__ == "__main__":
    main()
