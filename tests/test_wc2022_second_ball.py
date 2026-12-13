#!/usr/bin/env python3
"""Tests pieza 160: segunda bola tras atajada WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_second_ball.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["saved_shots"]==334 and m["second_shots_15s"]==39 and m["goals_15s"]==8
    assert sum(x["n"] for x in D["by_category"])==334
    c={x["group"]:x for x in D["by_centrality"]}
    assert c["Atajada abierta (>4)"]["second_shot_pct"]>c["Atajada central (|y−40| ≤2)"]["second_shot_pct"]
    print("OK test_wc2022_second_ball")
if __name__=="__main__": main()
