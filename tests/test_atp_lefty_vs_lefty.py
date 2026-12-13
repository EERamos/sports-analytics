#!/usr/bin/env python3
"""Tests pieza 173: zurdo vs zurdo ATP (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/atp_lefty_vs_lefty.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["matches"]==26888
    k={x["kind"]:x for x in D["by_kind"]}
    assert k["LL"]["n"]==498 and sum(x["n"] for x in k.values())==26888
    assert k["LL"]["hold_pct"]==0.7742 and k["LL"]["hold_pct"]<k["RR"]["hold_pct"]
    assert k["LL"]["ace_pct"]<k["RR"]["ace_pct"]
    p={x["group"]:x for x in D["player_context"]}
    assert p["Zurdo en LL"]["hold_pct"]<p["Zurdo en LR"]["hold_pct"]
    assert D["lefties_in_ll"][0]["n"]==66
    print("OK test_atp_lefty_vs_lefty")
if __name__=="__main__": main()
