#!/usr/bin/env python3
"""Tests pieza 206: continuidad en despejes (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_kicker_punter_punts.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["counts"]["punts"]==11998 and m["punts_with_pair"]==11821
    assert m["counts"]["sin_kicker_partido"]==177 and m["pairs"]==247
    assert sum(x["n"] for x in D["by_pair_prior"])==11821
    ch={x["group"]:x for x in D["by_kicker_change"]}
    assert ch["Kicker distinto al despeje anterior"]["n"]==173
    assert ch["Kicker distinto al despeje anterior"]["gross_mean"]==46.9
    assert D["leaders"][0]["pair_punts"]==384
    print("OK test_nfl_kicker_punter_punts")
if __name__=="__main__": main()
