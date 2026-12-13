#!/usr/bin/env python3
"""Tests pieza 241: huella entrada x nivel (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_entry_level.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["matches"]==26995 and D["meta"]["tourney_date_max"]=="20260525"
    assert len(D["cells"])==14 and len(D["absent_cells"])==6
    assert all(x["level"] in ("D","F") for x in D["absent_cells"])
    c={x["group"]:x for x in D["cells"]}
    assert c["Lucky loser (LL) · Grand Slam (G)"]["hold_pct_gap_vs_direct_pp"]==-6.07
    assert c["Lucky loser (LL) · Grand Slam (G)"]["small_cell"] is True
    assert c["Directa · Finales (F)"]["hold_pct"]==0.8289
    print("OK test_atp_style_entry_level")
if __name__=="__main__": main()
