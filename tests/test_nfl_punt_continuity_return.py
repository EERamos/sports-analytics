#!/usr/bin/env python3
"""Tests pieza 210: continuidad y retorno en despejes (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_punt_continuity_return.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["punts_with_pair"]==11767 and m["pairs"]==247
    assert m["counts"]["bloqueados_excluidos"]==54
    assert sum(x["n"] for x in D["by_pair_prior"])==11767
    assert D["by_pair_prior"][0]["return_yards_mean"]==3.87
    assert D["by_pair_prior"][-1]["return_yards_mean"]==4.11
    ch={x["group"]:x for x in D["by_kicker_change"]}
    assert ch["Kicker distinto al despeje anterior"]["n"]==173
    assert ch["Kicker distinto al despeje anterior"]["return_yards_mean"]==4.42
    assert D["leaders"][0]["punter"]=="T.Townsend"
    print("OK test_nfl_punt_continuity_return")
if __name__=="__main__": main()
