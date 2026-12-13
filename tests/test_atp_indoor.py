#!/usr/bin/env python3
"""Tests pieza 73: bajo techo proxy ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_indoor.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["eval_matches"]==28931
    assert m["indoor_matches"]==3172 and m["outdoor_matches"]==10077
    assert m["excluded_matches"]==15682
    assert "Sin campo venue" in m["limit_label"]
    assert "Paris Masters" in m["indoor_names"] and "Shanghai Masters" not in m["indoor_names"]
    v={x["key"]:x for x in D["by_venue"]}
    assert v["indoor"]["serve_won_pct"]>v["outdoor"]["serve_won_pct"]
    assert v["indoor"]["ace_pct"]>v["outdoor"]["ace_pct"]
    assert v["indoor"]["df_pct"]<v["outdoor"]["df_pct"]
    assert v["indoor"]["residual_per_100"]>v["outdoor"]["residual_per_100"]
    assert D["players"][0]["player"]=="Alexander Bublik"
    assert D["players"][-1]["player"]=="Denis Shapovalov"
    assert abs(m["split_half_indoor"]["r"])<0.2
    print("OK test_atp_indoor")
if __name__=="__main__": main()
