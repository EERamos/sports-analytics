#!/usr/bin/env python3
"""Tests pieza 196: bandas de duración del pase (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_duration.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["total_passes"]==68515 and m["with_duration"]==68514 and m["without_duration"]==1
    assert m["duration_median"]==1.34 and m["mid_length_10_20"]==27618 and m["long_length_20_30"]==15525
    assert sum(x["n"] for x in D["by_duration"])==68514
    a={x["group"]:x for x in D["by_duration"]}
    assert a["3+ s"]["n"]==4207 and a["3+ s"]["complete_pct"]==0.4405
    assert a["<0.5 s"]["complete_pct"]==0.2684
    mid={x["group"]:x for x in D["by_duration_mid_length"]}
    assert mid["10–20 m · 1–1.5 s"]["complete_pct"]==0.937
    assert mid["10–20 m · 2–3 s"]["complete_pct"]==0.7641
    assert D["teams"][0]["team"]=="Spain" and D["teams"][0]["duration_med"]==1.22
    print("OK test_wc2022_pass_duration")
if __name__=="__main__": main()
