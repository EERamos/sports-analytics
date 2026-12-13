#!/usr/bin/env python3
"""Tests pieza 133: semillas/sorpresas ATP por ronda (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_seed_upsets.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches_played"]==28701 and m["cutoff_tourney_date"]=="20260525"
    o=m["overall"]; assert o["seed_vs_unseeded"]==14669 and o["upsets_unseeded"]==4516
    assert abs(o["upset_rate"]-0.3079)<0.001
    by={x["round"]:x for x in D["by_round"]}
    assert abs(by["R128"]["upset_rate"]-0.2125)<0.001
    assert abs(by["SF"]["upset_rate"]-0.3746)<0.001
    assert by["R128"]["seed_vs_seed"]==0
    assert sum(x["n"] for x in D["by_round"])==28701
    assert m["finals"]==714 and m["champion_seed"]["no sembrado"]==175
    bands={x["group"]:x for x in D["by_seed_band"]}
    assert bands["Semilla 1–4 vs no sembrado"]["upset_rate"]<bands["Semilla 5–8 vs no sembrado"]["upset_rate"]
    print("OK test_atp_seed_upsets")
if __name__=="__main__": main()
