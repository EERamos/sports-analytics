#!/usr/bin/env python3
"""Tests pieza 202: snapper/holder proxy (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_snapper_holder_proxy.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["pbp_columns"]==372 and m["snap_holder_columns"]==[]
    assert m["fg_with_punter"]==6034 and m["pairs"]==231
    assert D["by_pair_prior"][0]["n"]==231 and D["by_pair_prior"][0]["fg_pct"]==0.8961
    c={x["group"]:x for x in D["by_punter_change"]}
    assert c["Punter distinto al FG anterior"]["n"]==92
    assert D["xp"]["n"]==6814 and D["xp"]["xp_pct"]==0.9517
    print("OK test_nfl_snapper_holder_proxy")
if __name__=="__main__": main()
