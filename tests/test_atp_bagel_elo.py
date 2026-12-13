#!/usr/bin/env python3
"""Tests pieza 125: bagel/breadstick por Elo ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_bagel_elo.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==30909 and m["sets"]==81511
    o=m["overall"]; assert o["bagel_fav"]==1292 and o["bagel_dog"]==580
    g={x["group"]:x for x in D["by_gap"]}
    assert sum(x["n"] for x in D["by_gap"])==30909
    # el bagel total no crece monótono: parejo 2.63% > 200-299 2.00%, 300+ salta
    assert g["Elo 0–49"]["bagel_per_set"]>g["200–299"]["bagel_per_set"]
    assert g["300+"]["bagel_fav_per_set"]>0.025 and g["300+"]["bagel_dog_per_set"]<0.003
    assert g["300+"]["bread_fav_per_set"]>0.10
    assert D["players"][0]["player"]=="Rafael Nadal"
    print("OK test_atp_bagel_elo")
if __name__=="__main__": main()
