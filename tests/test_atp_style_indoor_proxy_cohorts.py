#!/usr/bin/env python3
"""Tests pieza 225: huella ATP indoor proxy (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_indoor_proxy_cohorts.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches_indoor"]==3094 and m["matches_outdoor"]==9750
    assert m["qualified_players"]==133 and "Paris Masters" in m["indoor_list"]
    lg={x["cohort"]:x for x in D["league"]}
    assert lg["indoor"]["hold_pct"]==0.8167 and lg["outdoor"]["hold_pct"]==0.7988
    g={x["key"]:x for x in D["gaps"]}
    assert g["hold_pct"]["gap_pp"]==1.79 and g["df_pct"]["gap_pp"]==-0.64
    assert D["by_tourney"][0]["tourney"]=="Tour Finals"
    c={x["key"]:x for x in D["correlations"]}
    assert c["ace"]["r"]==0.948 and c["hold"]["r"]==0.776
    print("OK test_atp_style_indoor_proxy_cohorts")
if __name__=="__main__": main()
