#!/usr/bin/env python3
"""Tests pieza 32: árbitros/faltas WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_referee_fouls.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==64 and m["fouls"]==1775 and m["cards"]==224
    assert m["cards_from_fouls"]+m["bad_behaviour_cards"]==224
    assert m["referees_named"]==29 and m["matches_without_referee_in_metadata"]==1
    assert sum(r["fouls"] for r in D["matches_detail"])==1775
    assert sum(r["cards"] for r in D["matches_detail"])==224
    assert sum(z["fouls"] for z in D["zones"])==1775
    assert sum(b["fouls"] for b in D["minute_bins"])==1775
    refs={r["referee"]:r for r in D["referees"]}
    assert refs["Michael Oliver"]["fouls_per_match"]==41.33
    assert refs["Michael Oliver"]["fouls_per_match_shrunk"]>refs["Antonio Miguel Mateu Lahoz"]["fouls_per_match_shrunk"]
    top=D["matches_detail"][0]
    assert top["home"]=="Netherlands" and top["fouls"]==59 and top["cards"]==13
    assert top["bad_behaviour_cards"]==9
    zones={z["zone"]:z for z in D["zones"]}
    assert zones["propio"]["cards_per_100_fouls"]>zones["rival"]["cards_per_100_fouls"]
    teams={t["team"]:t for t in D["teams"]}
    assert len(teams)==32 and teams["Netherlands"]["fouls_per_match"]==19.8
    assert 0.55<m["corr_match_fouls_cards"]<0.68
    print("OK test_wc2022_referee_fouls")
if __name__=="__main__": main()
