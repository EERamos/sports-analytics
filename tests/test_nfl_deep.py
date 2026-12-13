#!/usr/bin/env python3
"""Tests pieza 78: tiro profundo NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_deep.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["attempts"]==102954 and m["deep_attempts"]==11888
    assert "personnel" in m["limit_label"]
    b={x["group"]:x for x in D["by_band"]}
    assert sum(x["n"] for x in D["by_band"])==102954
    assert b["15–19"]["epa"]>b["20–29"]["epa"]>b["<0"]["epa"]
    assert b["30+"]["int_pct"]>b["20–29"]["int_pct"]>b["0–4"]["int_pct"]
    c={x["group"]:x for x in D["comparison"]}
    assert c["Profundo (20+)"]["epa"]>5*c["Corto (<15)"]["epa"]
    assert c["Profundo (20+)"]["epa_resid"]>0>c["Corto (<15)"]["epa_resid"]
    p=D["persistence"]; assert p["deep_share_r"]>p["epa_r"]>0
    assert D["qb_seasons"][0]["qb"]=="R.Wilson"
    print("OK test_nfl_deep")
if __name__=="__main__": main()
