#!/usr/bin/env python3
"""Tests pieza 94: scramble QB NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_qb_scramble.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["runs"]==80695 and m["excluded"]["snap_abortado"]==554
    g={x["group"]:x for x in D["groups"]}
    assert g["Scramble QB"]["n"]==5696 and g["Scramble QB"]["epa"]==0.404
    assert g["Scramble QB"]["epa"]>g["Diseñada QB (incl. sneak)"]["epa"]>g["Diseñada no-QB"]["epa"]
    assert D["qbs"][0]["qb"]=="J.Allen"
    assert D["persistence"]["scramble_rate_corr"]>D["persistence"]["scramble_epa_corr"]
    print("OK test_nfl_scramble")
if __name__=="__main__": main()
