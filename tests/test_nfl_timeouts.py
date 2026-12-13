#!/usr/bin/env python3
"""Tests pieza 102: timeouts NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_timeouts.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["timeouts"]==11535 and m["games"]==1553
    assert m["challenge_timeouts_excluded"]==427
    assert sum(x["n"] for x in D["by_quarter"])==11535
    c={x["group"]:x for x in D["by_clock"]}
    assert c["<=2:00 de mitad"]["share"]>0.55
    fg={x["group"]:x for x in D["fg_icing"]}
    assert fg["FG 50+ · con icing"]["made_pct"]<fg["FG 50+ · sin icing"]["made_pct"]
    assert D["teams"][0]["team"]=="GB"
    print("OK test_nfl_timeouts")
if __name__=="__main__": main()
