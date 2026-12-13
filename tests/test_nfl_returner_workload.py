#!/usr/bin/env python3
"""Tests pieza 194: carga del retornador NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_returner_workload.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["pairs"]==4352 and m["returner_games"]==5442
    assert m["counts"]["punt_returns"]==8404 and m["counts"]["ko_returns"]==7399
    assert sum(x["n"] for x in D["by_prev_returns"])==4352
    a={x["group"]:x for x in D["by_prev_returns"]}
    assert a["4+ retornos"]["next_yards_per_return"]==13.52 and a["1 retorno previo"]["next_yards_per_return"]==16.96
    t={x["group"]:x for x in D["by_type_load"]}
    assert t["Solo punt · 3+ previos"]["next_yards_per_return"]>t["Solo punt · 1–2 previos"]["next_yards_per_return"]
    assert t["Solo kickoff · 3+ previos"]["next_yards_per_return"]>t["Solo kickoff · 1–2 previos"]["next_yards_per_return"]
    assert D["leaders"][0]["name"]=="D.Meyers" and D["leaders"][0]["per_game"]==6.45
    print("OK test_nfl_returner_workload")
if __name__=="__main__": main()
