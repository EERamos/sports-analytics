#!/usr/bin/env python3
"""Tests pieza 52: compactez freeze frame WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_defensive_compactness.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==64 and m["shots_with_frame"]==1424 and m["goals"]==150
    assert m["mean_defenders_in_frame"]<11 and "condicionada" in m["proxy_label"]
    b=D["by_metric"]["between"]
    assert sum(r["n"] for r in b)==1424
    assert b[0]["xg_per_shot"]>0.15 and b[2]["xg_per_shot"]<0.05
    assert b[0]["xg_per_shot"]>4*b[2]["xg_per_shot"]
    bx=D["by_metric"]["block_x"]; assert bx[2]["xg_per_shot"]>2*bx[0]["xg_per_shot"]
    sy=D["by_metric"]["spread_y"]; assert sy[0]["xg_per_shot"]>sy[2]["xg_per_shot"]
    assert len(D["teams"])==32
    assert D["teams"][0]["team"]=="Brazil" and D["teams"][-1]["team"]=="Serbia"
    assert D["shot_correlations"]["between"]<-0.4
    print("OK test_wc2022_compactness")
if __name__=="__main__": main()
