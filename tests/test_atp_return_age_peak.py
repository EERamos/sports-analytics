#!/usr/bin/env python3
"""Tests pieza 117: edad pico resto ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_return_age.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==27053 and m["player_rows"]==54106
    b={x["group"]:x for x in D["bands"]}
    assert abs(b["21–24"]["return_pts_won"]-b["33–36"]["return_pts_won"])<0.002  # meseta
    assert b["37+"]["return_pts_won"]<b["33–36"]["return_pts_won"]-0.02
    assert m["peak_return_age"]==29 and m["median_best_return_age_players"]==27.0
    assert sum(x["n"] for x in D["bands"])==54081
    print("OK test_atp_return_age_peak")
if __name__=="__main__": main()
