#!/usr/bin/env python3
"""Tests pieza 404: entropía por rango del intervalo (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_interval_range.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["total_passes"]==68515 and m["possessions_with_pass"]==10457
    assert m["single_pass_possessions"]==1725 and m["zero_interval_range_possessions"]==3060
    assert m["median_of_interval_ranges"]==2.487
    assert m["interval_range_band_possessions"]=={"baja":3785,"media":1962,"alta":2993,"muyalta":1717}
    g={x["share_group"]:x for x in D["by_share_group"]}
    assert sum(x["passes"] for x in g.values())==68515
    assert [g[k]["joint_entropy_bits"] for k in ("baja","media","alta","muyalta")]==[5.163,5.205,5.231,5.24]
    assert g["muyalta"]["complete_pct"]==0.8649 and g["muyalta"]["shot_possession_pct"]==0.1893
    assert g["baja"]["complete_pct"]==0.6253
    assert D["no_single_groups"][0]["joint_entropy_bits"]==5.117
    assert D["no_single_groups"][0]["complete_pct"]==0.6838
    assert D["longposs_only"][3]["joint_entropy_bits"]==5.234
    assert D["correlations"][0]["r"]==0.811
    print("OK test_wc2022_pass_entropy_possession_interval_range")
if __name__=="__main__": main()
