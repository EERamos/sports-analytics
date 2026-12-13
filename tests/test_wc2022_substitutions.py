#!/usr/bin/env python3
"""Tests pieza 20: cambios WC2022 (JSON generado, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_substitutions.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["substitutions"]==587 and D["meta"]["matches"]==64
    assert D["meta"]["outcomes"]=={"Tactical":547,"Injury":40}
    assert sum(D["by_state_counts"].values())==587
    assert sum(r["subs"] for r in D["timing_buckets_15min"])==587
    ex=D["excess_vs_baseline"]
    assert all(0.05<ex[k]<0.10 for k in ("perdiendo","empatado","ganando"))
    assert abs(ex["todos"]-0.075)<0.002
    # línea base: efecto marcador (perdiendo mejora, ganando empeora)
    assert D["baseline_grid_50_85"]["perdiendo"]["delta"]>0>D["baseline_grid_50_85"]["ganando"]["delta"]
    assert D["impact_first_in_block_15min"]["todos"]["n"]==402
    assert D["meta"]["goals_by_substitutes"]==30 and D["meta"]["goals_total_shots"]==169
    assert D["substitutes_by_xg"][0]["player"].startswith("Lautaro")
    assert max(r["goals"] for r in D["substitutes_by_goals"])==2
    print("OK test_wc2022_substitutions")
if __name__=="__main__": main()
