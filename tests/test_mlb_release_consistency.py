#!/usr/bin/env python3
"""Tests pieza 155: consistencia punto de suelta MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_release_consistency.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["rows_seen"]==124611 and m["release_pos_present"]==124551 and m["bip"]==123869
    assert m["pitcher_type_cells_100plus"]==268 and m["pitchers_300plus"]==135
    q=D["dispersion_quartiles"]; assert len(q)==4
    assert q[0]["xwoba"]<q[-1]["xwoba"] and q[0]["ev_mean"]<q[-1]["ev_mean"]
    g=D["centroid_gap_groups"]; assert len(g)==2
    assert abs(g[0]["xwoba"]-g[1]["xwoba"])<=0.01
    assert D["pitchers"][0]["name"]=="Merrill Kelly"
    assert D["cells_most_consistent"][0]["radial_ft"]<D["cells_least_consistent"][-1]["radial_ft"]
    print("OK test_mlb_release_consistency")
if __name__=="__main__": main()
