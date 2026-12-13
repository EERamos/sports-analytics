#!/usr/bin/env python3
"""Tests pieza 113: edad pico saque ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_serve_age.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==27053 and m["player_rows"]==54106
    b={x["group"]:x for x in D["bands"]}
    assert abs(b["21–24"]["ace_pct"]-b["25–28"]["ace_pct"])<0.001
    assert b["37+"]["ace_pct"]>b["25–28"]["ace_pct"]+0.03
    assert m["median_best_ace_age_players"]==26.7
    assert sum(x["n"] for x in D["bands"])==54081  # 25 filas con edad <17 fuera de bandas
    print("OK test_atp_serve_age_peak")
if __name__=="__main__": main()
