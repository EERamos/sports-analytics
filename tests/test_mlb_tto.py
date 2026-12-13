#!/usr/bin/env python3
"""Tests pieza 43: tercera vuelta MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_tto.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["bip"]==123430 and m["date_max"]=="2026-09-27"
    assert sum(r["bip"] for r in D["by_tto"])==123430
    assert [r["xwoba"] for r in D["by_tto"][:3]]==[0.357,0.367,0.376]
    assert abs(m["league_diff_xwoba_3rd_1st"]-0.019)<0.001
    p=m["paired"]; assert p["outings"]==3977
    assert abs(p["xwoba"]["mean_diff"]-0.019)<0.001 and p["velo"]["mean_diff"]<-0.8
    assert "bolas en juego" in m["limits"]
    assert D["by_inning"][2]["xwoba"]<D["by_tto"][2]["xwoba"]
    assert all(r["bip"]>=300 and r["bip_3rd"]>=50 for r in D["pitchers_min300"])
    print("OK test_mlb_tto")
if __name__=="__main__": main()
