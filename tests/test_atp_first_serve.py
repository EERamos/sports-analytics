#!/usr/bin/env python3
"""Tests pieza 21: primer saque ATP (JSON generado, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_first_serve.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["matches"]==30437 and D["meta"]["cutoff"]=="2026-05-17"
    lg=D["league"]; assert lg["serve_pts"]==4915417
    # identidad total = p*W1+(1-p)*W2
    ident=lg["first_pct"]*lg["first_won_pct"]+(1-lg["first_pct"])*lg["second_won_pct"]
    assert abs(ident-lg["overall_won_pct"])<0.001
    be=D["breakeven"]; assert abs(be["gap_first_vs_second"]-0.2084)<0.001
    assert be["tolerable_w1_drop_for_plus_1pp"]<0
    q=D["quintiles_by_first_pct"]; assert len(q)==5
    assert q[0]["first_pct"]<q[-1]["first_pct"] and q[0]["first_won_pct"]>q[-1]["first_won_pct"]
    assert max(r["overall_won_pct"] for r in q)-min(r["overall_won_pct"] for r in q)<0.015
    w=D["within_player_seasons"]; assert w["pairs"]==806 and w["corr_dp_doverall"]>0>w["corr_dp_dw1"]
    assert D["qualified_min5000"][0]["player"]=="Ivo Karlovic"
    assert D["recent365_min1500"][0]["player"]=="Jannik Sinner"
    assert "SIN DATOS" in D["meta"]["tracking"]
    print("OK test_atp_first_serve")
if __name__=="__main__": main()
