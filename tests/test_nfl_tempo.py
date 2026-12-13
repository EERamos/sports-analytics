#!/usr/bin/env python3
"""Tests pieza 90: tempo/no-huddle NFL (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/nfl_tempo.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["plays"]==191301 and m["no_huddle_plays"]==19203
    assert m["play_clock_nonzero"]==0 and m["play_clock_total"]==269706
    assert m["gap_median_no_huddle_s"]<m["gap_median_huddle_s"]
    sit={x["group"]:x for x in D["by_situation"]}
    assert sit["Neutral (|dif| ≤8) · no-huddle"]["resid_epa"]>0.03
    assert sit["Neutral (|dif| ≤8) · no-huddle"]["epa"]>sit["Neutral (|dif| ≤8) · huddle"]["epa"]
    tempo={x["group"]:x for x in D["by_tempo_neutral"]}
    assert tempo["Neutral · ≤15 s"]["resid_epa"]<0<tempo["Neutral · 16–25 s"]["resid_epa"]
    assert D["teams"][0]["team"]=="WAS" and D["teams"][-1]["team"]=="KC"
    assert sum(x["n"] for x in D["by_huddle"])==191301
    print("OK test_nfl_tempo")
if __name__=="__main__": main()
