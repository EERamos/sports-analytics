#!/usr/bin/env python3
"""Tests pieza 25: estilos/matchups ATP (JSON generado, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_matchup_styles.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches_with_stats"]==30437 and m["qualified_players"]==293
    assert m["matches_both_qualified"]==25983 and m["cutoff"]=="2026-05-17"
    assert sum(m["archetype_counts"].values())==293
    assert m["archetype_counts"]["completo"]==9
    pairs={(p["archetype"],p["vs"]):p for p in D["archetype_pairs"]}
    assert len(pairs)==16
    # dirigido: espejos suman 1 en win_pct y n coincide
    for (a,b),p in pairs.items():
        q=pairs[(b,a)]
        assert p["directed_matches"]==q["directed_matches"]
        assert abs(p["win_pct"]+q["win_pct"]-1)<0.001
    assert pairs[("restador","sacador")]["residual_wins_per100_vs_rank"]>0.5
    assert pairs[("completo","base")]["residual_wins_per100_vs_rank"]>5
    assert D["lefty_vs_righty"]["residual_wins_per100_vs_rank"]<0
    assert D["taller_by_10cm"]["residual_wins_per100_vs_rank"]>2
    s=D["style_persistence"]
    assert s["ace_pct_corr_2015_2020_vs_2021_2026"]>0.9
    assert s["return_won_corr"]>0.7
    assert D["players"][0]["player"]=="Novak Djokovic"
    assert "in-sample" in m["definition"]
    print("OK test_atp_matchup_styles")
if __name__=="__main__": main()
