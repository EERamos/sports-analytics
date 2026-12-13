#!/usr/bin/env python3
"""Tests pieza 110: targets zona roja NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_red_zone_targets.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["targets"]==13590
    g={x["group"]:x for x in D["groups"]}
    assert g["TE"]["epa_per_target"]>g["WR"]["epa_per_target"]+0.08
    assert g["TE dentro de 10"]["td_pct"]>g["WR dentro de 10"]["td_pct"]
    assert abs(m["corr_hhi_epa"])<0.05
    assert m["persist_te_share_r"]>m["persist_hhi_r"]
    assert D["players"][0]["player"]=="G.Kittle"
    print("OK test_nfl_red_zone_targets")
if __name__=="__main__": main()
