#!/usr/bin/env python3
"""Tests pieza 89: costo doble falta ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_double_fault.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==27035 and m["identity_anomalies"]==7
    lg=m["league"]; assert lg["df"]==161124 and abs(lg["df_per_second_pct"]-0.096)<0.001
    assert abs(lg["cost_per_df_pts"]-lg["second_won_non_df_pct"])<0.002
    assert lg["second_won_non_df_pct"]>lg["second_won_pct"]
    s={x["group"]:x for x in D["by_surface"]}
    assert s["Hierba"]["df_per_second_pct"]>s["Arcilla"]["df_per_second_pct"]
    assert s["Hierba"]["cost_pts_per_match"]>s["Arcilla"]["cost_pts_per_match"]
    sens={x["df_drop_pp"]:x for x in D["sensitivity"]}
    assert abs(sens[1.0]["gain_pts_per_100_second"]-0.56)<0.02
    assert D["players_lowest_df"][0]["player"]=="Mikhail Kukushkin"
    assert D["players_highest_df"][0]["player"]=="Maxime Cressy"
    assert D["persistence"]["df_rate_year_corr"]>0.8
    print("OK test_atp_double_fault")
if __name__=="__main__": main()
