#!/usr/bin/env python3
"""Tests pieza 121: altura contra resto ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_height_return.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==26688 and m["player_rows"]==53376
    b={x["group"]:x for x in D["bands"]}
    assert b["198+ cm"]["serve_pts_won"]>b["<178 cm"]["serve_pts_won"]+0.05
    assert b["198+ cm"]["return_pts_won"]<b["<178 cm"]["return_pts_won"]
    assert b["198+ cm"]["total_pts_won"]>b["<178 cm"]["total_pts_won"]
    assert m["pp_per_10cm_serve"]>2 and m["pp_per_10cm_return"]<-1.5
    assert m["corr_ht_serve_players"]>0.6 and m["corr_ht_return_players"]<-0.45
    assert D["players"][0]["player"]=="Novak Djokovic"
    print("OK test_atp_height_return_tradeoff")
if __name__=="__main__": main()
