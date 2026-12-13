#!/usr/bin/env python3
"""Tests pieza 197: huella ATP por mano (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_style_handedness_cohorts.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches_hard"]==15799 and m["qualified"]=={"L":44,"R":272}
    assert "2026-05-25" in m["source"] and "CC BY-NC-SA" in m["license"]
    lg={x["hand"]:x for x in D["league"]}
    assert lg["L"]["matches"]==4090 and lg["L"]["ace_pct"]==0.079 and lg["L"]["hold_pct"]==0.7962
    assert lg["R"]["ace_pct"]==0.0894 and lg["R"]["hold_pct"]==0.8033
    gaps={x["key"]:x["gap_pp"] for x in D["gaps"]}
    assert gaps["ace_pct"]==-1.04 and gaps["second_won_pct"]==0.48 and gaps["first_in_pct"]==0.81
    assert D["players_left"][0]["name"]=="Ben Shelton"
    assert D["players_right"][0]["name"]=="John Isner"
    print("OK test_atp_style_handedness_cohorts")
if __name__=="__main__": main()
