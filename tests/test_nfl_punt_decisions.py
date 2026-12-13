#!/usr/bin/env python3
"""Tests pieza 50: despejes NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_decisions.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["punts"]==11998 and m["season_2026_in_progress"] is True
    assert abs(m["overall"]["net_field"]-41.7)<0.3 and m["overall"]["blocked"]==54
    assert sum(r["n"] for r in D["punts_by_band"])==11998
    band={r["group"]:r for r in D["punts_by_band"]}
    assert band["Rival 49–40 (y 40–49)"]["inside20_pct"]>0.7
    assert band["Rival 49–40 (y 40–49)"]["touchback_pct"]>band["Propia 21–30 (y 70–79)"]["touchback_pct"]
    o=D["decisions_overall"]
    assert o["n"]==7672 and abs(o["model_go_pct"]-0.331)<0.02 and o["ep_left_per_decision"]>0.05
    d={r["group"]:r for r in D["decisions_by_distance"]}
    assert d["4ª y 1"]["punt_pct"]>0.5 and d["4ª y 1"]["model_go_pct"]==1.0
    assert sum(r["n"] for r in D["decisions_by_yardline"])==7672
    assert D["punters_min100"][0]["punter"]=="L.Cooke"
    print("OK test_nfl_punt_decisions")
if __name__=="__main__": main()
