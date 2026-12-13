#!/usr/bin/env python3
"""Tests pieza 200: zona del receptor (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_recipient_zone.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["total_passes"]==68515 and m["completed"]==56346 and m["recipient_named"]==63735
    assert sum(x["n"] for x in D["by_zone"])==68515
    assert sum(x["n"] for x in D["transitions"])==68515
    z={x["group"]:x for x in D["by_zone"]}
    assert z["Ataque · Central"]["n"]==5705 and z["Ataque · Central"]["complete_pct"]==0.4738
    assert z["Ataque · Central"]["xt_per_attempt"]==0.016
    assert D["recipients"][0]["receptions"]==281 and D["recipients"][0]["xt_received_per_rec"]==0.0101
    print("OK test_wc2022_pass_recipient_zone")
if __name__=="__main__": main()
