#!/usr/bin/env python3
"""Tests pieza 164: pase filtrado denominador completo WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_through_ball.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["total_passes"]==68515 and m["through_attempts"]==254
    assert sum(x["n"] for x in D["by_outcome"])==254
    assert sum(x["n"] for x in D["by_origin"])==254
    c={x["group"]:x for x in D["comparison"]}
    assert c["Pase filtrado (through ball)"]["xg_per_100_attempts"]>5*c["Otro pase originado en x≥80"]["xg_per_100_attempts"]
    assert c["Pase filtrado (through ball)"]["complete_pct"]<0.35
    print("OK test_wc2022_through_ball")
if __name__=="__main__": main()
