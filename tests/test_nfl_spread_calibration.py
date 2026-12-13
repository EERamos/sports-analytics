#!/usr/bin/env python3
"""Tests pieza 130: calibración spread NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_spread_calibration.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["games_reg"]==1553 and m["games_post"]==65
    o=m["overall"]; assert abs(o["fav_win_pct"]-0.6658)<0.001 and abs(o["fav_cover_pct"]-0.497)<0.001
    assert o["push"]==40 and abs(m["corr_spread_result"]-0.461)<0.001
    bands=D["bands"]; assert sum(x["n"] for x in bands)==1553
    assert bands[0]["fav_win_pct"]<0.55 and bands[-1]["fav_win_pct"]>0.85
    k={x["group"]:x for x in D["key_numbers"]}
    assert abs(k["Spread exacto 3"]["push_pct"]-0.1043)<0.001
    t=m["total_line_agg"]; assert t["over"]+t["under"]+t["push"]==1553
    print("OK test_nfl_spread_calibration")
if __name__=="__main__": main()
