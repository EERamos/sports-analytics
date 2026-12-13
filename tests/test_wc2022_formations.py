#!/usr/bin/env python3
"""Tests pieza 28: formaciones WC2022 (JSON generado, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_formations.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==64 and m["teams"]==32 and m["team_matches"]==128
    assert sum(m["starting_formations"].values())==128
    assert m["starting_formations"]["4-3-3"]==36 and m["starting_formations"]["4-2-3-1"]==32
    assert m["tactical_shifts"]==243 and m["shifts_changing_formation"]+m["shifts_same_formation"]==243
    assert m["shifts_changing_formation"]==90 and m["matches_with_formation_change"]==48
    forms={r["formation"]:r for r in D["formations"]}
    assert abs(sum(r["minutes"] for r in D["formations"])-m["total_team_minutes"])<1
    assert forms["4-2-3-1"]["xg_diff_per90"]>0.4>forms["4-3-3"]["xg_diff_per90"]>0
    assert forms["4-4-2"]["xg_diff_per90"]<0 and forms["4-1-4-1"]["min_losing_share"]>0.35
    back={r["back_line"]:r for r in D["back_lines"]}
    assert back[3]["xg_diff_per90"]<-0.3<0<back[4]["xg_diff_per90"]
    mu={(r["back_for"],r["back_against"]):r for r in D["matchups"]}
    assert abs(mu[(3,4)]["xg_diff_per90"]+mu[(4,3)]["xg_diff_per90"])<0.01
    assert mu[(3,4)]["xg_diff_per90"]<-0.4
    assert len(D["teams"])==32
    esp=[t for t in D["teams"] if t["team"]=="Spain"][0]
    assert esp["modal_share"]==1.0 and esp["distinct_formations"]==1
    arg=[t for t in D["teams"] if t["team"]=="Argentina"][0]
    assert arg["modal_share"]<0.4 and arg["xg_diff_per90"]>0.8
    assert any(r["team"]=="France" and r["formation"]=="4-4-2" for r in D["final_timeline"])
    print("OK test_wc2022_formations")
if __name__=="__main__": main()
