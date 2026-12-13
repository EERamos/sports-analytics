#!/usr/bin/env python3
"""Tests pieza 112: cabezazos WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_headed.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["headed"]==252 and m["shots"]==1453
    assert m["height_counts"]=={"High Pass":228,"Low Pass":5}
    o={x["group"]:x for x in D["origins"]}
    assert sum(x["n"] for x in D["origins"])==252
    assert o["Centro juego abierto"]["goals"]==17 and o["Córner"]["goals"]==2
    assert o["Centro juego abierto"]["goals"]>o["Centro juego abierto"]["xg"]+5
    assert o["Córner"]["goals"]<o["Córner"]["xg"]-4
    assert D["players"][0]["player"]=="Olivier Giroud"
    print("OK test_wc2022_headed_shots")
if __name__=="__main__": main()
