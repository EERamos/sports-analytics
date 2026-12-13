#!/usr/bin/env python3
"""Tests pieza 51: spray/defensa MLB (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/mlb_spray_defense.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["contact_conditional"] is True and m["seasons_in_cache"]==[2026]
    assert "No posible" in m["shift_ban_comparison"]
    assert sum(r["bip"] for r in D["by_stand_sector"])==m["bip"]==123321
    assert abs(m["overall"]["pull_rate"]-0.448)<0.01
    sec={r["group"]:r for r in D["by_stand_sector"]}
    assert sec["Diestro · Centro"]["xwoba"]>sec["Diestro · Pull"]["xwoba"]>sec["Diestro · Opuesto"]["xwoba"]
    usage={r["group"]:r for r in D["alignment_usage"]}
    assert abs(sum(r["usage_share"] for r in usage.values())-1)<0.01
    assert usage["Infield shade"]["usage_share"]>usage["Strategic"]["usage_share"]
    ps=m["paired_summary"]
    assert ps["batters"]==173 and ps["avg_nonstandard"]<ps["avg_standard"]
    assert D["defensive_teams"][0]["team"]=="NYY"
    assert D["pull_leaders_min250"][0]["player"].startswith("Schwarber")
    print("OK test_mlb_spray_defense")
if __name__=="__main__": main()
