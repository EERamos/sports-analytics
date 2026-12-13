#!/usr/bin/env python3
"""Tests pieza 36: penales/VAR WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_penalties.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==64 and m["pens"]==23 and m["pen_goals"]==17 and m["total_goals"]==172
    assert abs(m["conversion"]-0.739)<0.001 and abs(m["expected_goals"]-18.02)<0.01
    assert "VAR" in m["var_blocker"] and not any("VAR" in t for t in m["event_types"])
    assert sum(g["pens"] for g in D["by_stage"])==23
    assert sum(g["pens"] for g in D["by_state"])==23
    delay={g["group"]:g for g in D["by_delay"]}
    assert delay["<90 s"]["goals"]+delay["90-150 s"]["goals"]==13
    assert delay["150+ s"]["pens"]==10 and delay["150+ s"]["goals"]==4
    assert D["teams"][0]["team"]=="Argentina" and D["teams"][0]["for"]==5 and D["teams"][0]["net_pens"]==3
    so=D["shootout"]
    assert so["kicks"]==41 and so["goals"]==26 and so["matches"]==5 and so["first_team_wins"]==2
    assert sum(g["pens"] for g in so["by_kick"])==41
    print("OK test_wc2022_penalties")
if __name__=="__main__": main()
