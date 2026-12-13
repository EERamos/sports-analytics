#!/usr/bin/env python3
"""Tests pieza 74: blitz/rushers NFL FTN (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_blitz.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["dropbacks"]==94732
    assert 0.27<m["blitz_share"]<0.29 and m["anomalies_excluded"]>0
    assert "sin personnel" in m["limit_label"]
    r={x["group"]:x for x in D["by_rushers"]}
    assert sum(x["n"] for x in D["by_rushers"])==94732
    assert r["6+"]["epa"]<0<r["5"]["epa"]
    assert abs(r["5"]["epa"]-r["4"]["epa"])<0.01
    assert r["6+"]["sack_pct"]>r["4"]["sack_pct"]
    b={x["group"]:x for x in D["by_blitzers"]}
    assert b["2+"]["epa_resid"]<b["1"]["epa_resid"]<b["0"]["epa_resid"]
    d={x["group"]:x for x in D["definitions"]}
    assert d["Blitz FTN (blitzers ≥1)"]["epa"]<d["Sin blitz FTN (0)"]["epa"]
    assert abs(d["Blitz FTN (blitzers ≥1)"]["int_pct"]-d["Sin blitz FTN (0)"]["int_pct"])<0.005
    assert D["defenses"][0]["team"]=="MIN" and D["defenses"][0]["blitz_share"]>0.44
    assert D["by_year"][0]["blitz_share"]<D["by_year"][-1]["blitz_share"]
    purdy=[q for q in D["qbs"] if q["player"]=="B.Purdy"][0]
    assert purdy["diff"]>0.1 and purdy["resid_vs_rush_mix"]>0.15
    print("OK test_nfl_blitz")
if __name__=="__main__": main()
