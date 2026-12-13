#!/usr/bin/env python3
"""Tests pieza 98: RPO FTN NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_rpo.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["plays"]==156859 and m["rpo"]==8020
    assert sum(x["n"] for x in D["groups"])==156859
    g={x["group"]:x for x in D["groups"]}
    assert g["RPO · pase"]["resid_epa"]>0>g["RPO · carrera"]["resid_epa"]
    assert g["RPO · pase"]["int_pct"]<g["No RPO · pase"]["int_pct"]/2
    assert D["by_year"][0]["run_share"]<0.6<D["by_year"][-1]["run_share"]
    assert D["teams"][0]["team"]=="KC" and D["teams"][-1]["team"]=="LA"
    print("OK test_nfl_rpo")
if __name__=="__main__": main()
