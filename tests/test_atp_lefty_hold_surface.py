#!/usr/bin/env python3
"""Tests pieza 169: hold zurdo por superficie ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_lefty_hold_surface.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==26888 and m["server_rows"]==53776
    assert all(v<0 for v in m["hold_gap_pp_by_surface"].values())
    h={x["group"]:x for x in D["by_hand"]}
    assert h["Sacador zurdo"]["hold_pct"]<h["Sacador diestro"]["hold_pct"]
    assert h["Sacador zurdo"]["bp_faced_per_game"]>h["Sacador diestro"]["bp_faced_per_game"]
    assert h["Sacador zurdo"]["bp_saved_pct"]>h["Sacador diestro"]["bp_saved_pct"]
    assert sum(x["n"] for x in D["cross_surface"])==53776
    print("OK test_atp_lefty_hold_surface")
if __name__=="__main__": main()
