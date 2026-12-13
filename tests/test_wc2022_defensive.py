#!/usr/bin/env python3
"""Tests pieza 24: defensa/bloqueos WC2022 (JSON generado, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_defensive.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["matches"]==64 and m["teams"]==32 and m["defensive_actions"]==25180
    assert sum(m["by_type"].values())==25180
    assert sum(m["zones"].values())==25180
    assert m["shots_blocked"]==379 and m["shots_nonpen"]==1430
    assert abs(m["block_rate"]-379/1430)<0.001 and abs(m["xg_blocked"]-20.37)<0.05
    assert sum(m["block_events_linked"].values())==m["by_type"]["Block"]
    p=D["pass_under_pressure"]
    assert p["presionado_todos"]["completion_pct"]<p["libre_todos"]["completion_pct"]-0.10
    assert p["presionado_todos"]["passes"]+p["libre_todos"]["passes"]==68515
    assert D["teams"][0]["team"]=="Spain"
    assert max(D["teams"],key=lambda r:r["block_rate_shots_faced"])["team"]=="Denmark"
    assert max(D["teams"],key=lambda r:r["mean_action_x"])["team"]=="Germany"
    assert D["players_min180"][0]["player"]=="Daizen Maeda"
    assert all(r["minutes"]>=180 for r in D["players_min180"])
    c=D["correlations_teams32"]
    assert c["actions_per100opp_passes_vs_xg_conceded_pm"]<-0.3
    print("OK test_wc2022_defensive")
if __name__=="__main__": main()
