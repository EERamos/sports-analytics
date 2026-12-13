#!/usr/bin/env python3
"""Tests pieza 396: entropía por intervalo máximo (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_interval_max.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["total_passes"]==68515 and m["possessions_with_pass"]==10457
    assert m["single_pass_possessions"]==1725 and m["zero_interval_max_possessions"]==1725
    assert m["median_of_interval_maxs"]==4.411
    assert m["interval_max_band_possessions"]=={"baja":3343,"media":2645,"alta":3154,"muyalta":1315}
    g={x["share_group"]:x for x in D["by_share_group"]}
    assert sum(x["passes"] for x in g.values())==68515
    assert [g[k]["joint_entropy_bits"] for k in ("baja","media","alta","muyalta")]==[4.987,5.257,5.251,5.26]
    assert g["muyalta"]["complete_pct"]==0.8546 and g["muyalta"]["shot_possession_pct"]==0.2
    assert g["alta"]["shot_possession_pct"]==0.1319
    assert D["no_single_groups"][0]["joint_entropy_bits"]==4.802
    assert D["longposs_only"][3]["shot_possession_pct"]==0.2078
    assert D["correlations"][3]["r"]==0.493
    print("OK test_wc2022_pass_entropy_possession_interval_max")
if __name__=="__main__": main()
