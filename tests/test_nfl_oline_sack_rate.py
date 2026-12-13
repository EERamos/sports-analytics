#!/usr/bin/env python3
"""Tests pieza 22: proxies línea/sack NFL (JSON generado, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_oline_sack_rate.json").read_text(encoding="utf-8"))
def main():
    lg=D["league"]; assert lg["dropbacks"]==115748 and lg["sacks"]==7485
    assert abs(lg["sack_pct"]-0.0647)<0.001
    assert D["meta"]["excluded_no_down"]==543
    assert D["sack_cost"]["epa_per_sack_dropback"]<-1.4<D["sack_cost"]["epa_per_nonsack_dropback"]
    ctx={r["context"]:r for r in D["contexts"]}
    assert ctx["3o/4o_y_7+"]["sack_pct"]>0.10>ctx["1er_down"]["sack_pct"]
    teams=D["team_seasons_min300"]; assert len(teams)==192
    assert teams[0]["team"]=="BUF" and teams[0]["season"]==2024
    assert teams[-1]["team"]=="NYG" and teams[-1]["season"]==2023
    assert teams[0]["sack_observed_over_expected"]<0.5<teams[-1]["sack_observed_over_expected"]
    assert D["correlations_team_season"]["sack_pct_vs_epa"]<-0.5
    p=D["persistence"]; assert p["qb_sack_pct"]["r"]>p["team_sack_pct"]["r"]>0
    assert "prox" in D["meta"]["proxy_warning"].lower()
    print("OK test_nfl_oline_sack_rate")
if __name__=="__main__": main()
