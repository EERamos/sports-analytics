#!/usr/bin/env python3
"""Tests pieza 41: break points ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_break_points.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches_used"]==29582 and m["bp_faced"]==400702 and m["cutoff"]=="20260525"
    assert abs(m["save_rate"]-0.6113)<0.001 and abs(m["save_resid_pp"]+2.86)<0.01
    assert abs(m["convert_resid_pp"]-2.86)<0.01
    assert "15-40" in m["fields_note"]
    assert 0.1<m["persistence"]["save"]["corr"]<0.3
    assert sum(r["bp_faced"] for r in D["by_surface"])==400702
    assert sum(r["bp_faced"] for r in D["by_era"])==400702
    sin=[p for p in D["savers_min300"] if p["player"]=="Jannik Sinner"][0]
    assert abs(sin["resid_pp"])<0.2 and sin["n"]==2176
    assert D["converters_min300"][0]["player"]=="Nick Kyrgios"
    assert all(p["n"]>=300 for p in D["savers_min300"]+D["converters_min300"])
    print("OK test_atp_break_points")
if __name__=="__main__": main()
