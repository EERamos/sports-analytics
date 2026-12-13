#!/usr/bin/env python3
"""Tests pieza 392: entropía por intervalo mediano (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_interval_median.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["total_passes"]==68515 and m["possessions_with_pass"]==10457
    assert m["single_pass_possessions"]==1725 and m["zero_interval_median_possessions"]==1725
    assert m["median_of_interval_medians"]==2.576
    assert m["interval_median_band_possessions"]=={"baja":3285,"media":3667,"alta":2297,"muyalta":1208}
    g={x["share_group"]:x for x in D["by_share_group"]}
    assert sum(x["passes"] for x in g.values())==68515
    assert [g[k]["joint_entropy_bits"] for k in ("baja","media","alta","muyalta")]==[5.003,5.181,5.357,5.436]
    assert g["alta"]["complete_pct"]==0.83 and g["muyalta"]["complete_pct"]==0.7339
    assert g["muyalta"]["shot_possession_pct"]==0.1482 and g["baja"]["single_pass_share"]==0.5251
    assert D["contrasts"][0]["muyalta_menos_alta"]==0.079
    assert D["no_single_groups"][0]["joint_entropy_bits"]==4.852
    assert D["longposs_only"][3]["joint_entropy_bits"]==5.435
    assert D["correlations"][3]["r"]==0.931
    print("OK test_wc2022_pass_entropy_possession_interval_median")
if __name__=="__main__": main()
