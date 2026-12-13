#!/usr/bin/env python3
"""Tests pieza 60: switch/conducciones WC2022 (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_switch_carries.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["matches"]==64 and m["open_play_passes"]==62252 and m["carries"]==53764
    assert "periodo 5" in m["limit_label"]
    c={x["key"]:x for x in D["categories"]}
    assert c["switch"]["n"]==4912 and c["switch"]["xt_added_per_attempt"]>2.5*c["resto"]["xt_added_per_attempt"]
    assert c["diagonal_larga"]["completion_pct"]<0.6<c["switch"]["completion_pct"]
    dy=[x["xt_added_per_attempt"] for x in D["dy_buckets"]]
    assert dy==sorted(dy)
    top=D["carry_players"][0]; assert "Musiala" in top["player"] and top["xt_pos"]>1.4
    assert D["teams"][0]["team"]=="Spain" and D["teams"][0]["switches_per_match"]==60.0
    print("OK test_wc2022_switch_carries")
if __name__=="__main__": main()
