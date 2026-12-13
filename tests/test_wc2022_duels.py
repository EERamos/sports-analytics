#!/usr/bin/env python3
"""Tests pieza 64: duelos/segunda jugada WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_duels.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["aerial_won"]==2204 and m["aerial_lost"]==2204 and m["fifty_fifty"]==236
    assert "emparejados" in m["limit_label"]
    c={x["key"]:x for x in D["categories"]}
    assert c["aereo_ganado"]["xg_net_10s"]>0>c["aereo_perdido"]["xg_net_10s"]
    tackle_gap=c["tackle_ganado"]["xg_net_10s"]-c["tackle_perdido"]["xg_net_10s"]
    aerial_gap=c["aereo_ganado"]["xg_net_10s"]-c["aereo_perdido"]["xg_net_10s"]
    assert tackle_gap>4*aerial_gap
    assert c["5050_ganado"]["shot_for_10s_pct"]>5*c["5050_perdido"]["shot_for_10s_pct"]
    z={x["zone"]:x for x in D["aerial_zones"]}
    assert z["propio"]["won_pct"]>0.55>z["rival"]["won_pct"]
    assert z["rival"]["xg_net_10s_won"]>0>z["propio"]["xg_net_10s_won"]
    assert D["players"][0]["player"]=="Dejan Lovren" and D["players"][0]["won_pct"]>0.75
    print("OK test_wc2022_duels")
if __name__=="__main__": main()
