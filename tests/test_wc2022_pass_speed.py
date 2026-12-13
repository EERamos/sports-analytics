#!/usr/bin/env python3
"""Tests pieza 192: velocidad de pase proxy (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_speed.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]; assert m["total_passes"]==68515 and m["with_duration"]==68514 and m["without_duration"]==1
    assert m["speed_median"]==13.41 and m["mid_length_10_20"]==27618
    assert sum(x["n"] for x in D["by_speed"])==68514
    a={x["group"]:x for x in D["by_speed"]}
    assert a["15+ m/s"]["n"]==26209 and a["15+ m/s"]["complete_pct"]==0.7479 and a["15+ m/s"]["xt_per_attempt"]==0.0039
    mid={x["group"]:x for x in D["by_speed_mid_length"]}
    assert mid["10–20 m · 11–15 m/s"]["complete_pct"]==0.9425
    assert mid["10–20 m · 5–8 m/s"]["complete_pct"]==0.8178
    assert D["teams"][0]["team"]=="Spain" and D["teams"][0]["speed_mean"]==15.78
    assert D["players"][0]["player"]=="Frenkie de Jong"
    print("OK test_wc2022_pass_speed")
if __name__=="__main__": main()
