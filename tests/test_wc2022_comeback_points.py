#!/usr/bin/env python3
"""Tests pieza 128: remontadas/puntos desde perdiendo WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_comeback.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==64 and m["team_matches_trailed"]==66
    o=m["overall"]; assert (o["win"],o["draw"],o["loss"])==(8,9,49) and o["points"]==33
    assert abs(o["rescue_pct"]-0.2576)<0.001
    by={x["group"]:x for x in D["by_deficit"]}
    assert by["Perdió por 2+ (máx.)"]["win"]==0 and by["Perdió por 1 (máx.)"]["points"]==30
    assert sum(x["n"] for x in D["by_deficit"])==66
    st={x["group"]:x for x in D["by_stage"]}; assert st["Eliminatoria"]["win"]==0
    assert m["matches_winner_trailed"]==8 and D["teams"][0]["team"]=="Japan"
    assert D["teams"][0]["points_from_losing"]==6
    print("OK test_wc2022_comeback_points")
if __name__=="__main__": main()
