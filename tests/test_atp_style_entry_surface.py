#!/usr/bin/env python3
"""Tests pieza 237: huella entrada x superficie (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_entry_surface.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["matches"]==27038 and len(D["cells"])==12
    c={x["group"]:x for x in D["cells"]}
    assert c["Lucky loser (LL) · Dura"]["hold_pct_gap_vs_direct_pp"]==-5.67
    assert c["Wild card (WC) · Hierba"]["hold_pct_gap_vs_direct_pp"]==-4.31
    assert c["Directa · Hierba"]["hold_pct"]==0.8379
    assert sum(x["player_matches"] for x in D["by_entry"])==sum(x["player_matches"] for x in D["cells"])
    print("OK test_atp_style_entry_surface")
if __name__=="__main__": main()
