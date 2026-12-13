#!/usr/bin/env python3
"""Tests pieza 33: retiros/walkovers ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_retirements.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches_scheduled"]==32065 and m["matches_started"]==31870
    assert m["retirements"]==877 and m["walkovers"]==195 and m["defaults"]==10
    assert abs(m["ret_rate_started"]-877/31870)<0.0002
    assert sum(r["scheduled"] for r in D["by_year"])==32065
    assert sum(r["ret"] for r in D["by_year"])==877
    surf={r["group"]:r for r in D["by_surface"]}
    assert surf["Hard"]["ret_rate_started"]>surf["Clay"]["ret_rate_started"]
    lvl={r["group"]:r for r in D["by_level"]}
    assert lvl["G"]["ret_rate_started"]>lvl["A"]["ret_rate_started"]>lvl["D"]["ret_rate_started"]
    st=D["score_state_at_retirement"]["sets"]
    assert sum(st.values())==877 and st["retirado_ganando_sets"]==47
    assert st["retirado_perdiendo_sets"]>st["empatado_sets"]
    b=D["beneficiary_next_match_same_tournament"]
    assert b["gana_siguiente"]+b["pierde_siguiente"]+b["sin_siguiente_en_torneo"]==877
    assert b["gana_siguiente"]/(b["gana_siguiente"]+b["pierde_siguiente"])<0.5
    age={a["band"]:a for a in D["age_exposure"]}
    assert age["29-32"]["ret_per_100_player_matches"]>age["21-24"]["ret_per_100_player_matches"]
    assert D["players_min100_started"][0]["player"]=="Tomas Machac"
    print("OK test_atp_retirements")
if __name__=="__main__": main()
