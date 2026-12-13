#!/usr/bin/env python3
"""Tests pieza 384: entropía por varianza de duración (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_duration_variance.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["total_passes"]==68515 and m["possessions_with_pass"]==10457
    assert m["single_pass_possessions"]==1725 and m["zero_variance_possessions"]==3060
    assert m["median_of_duration_variances"]==0.903
    assert m["duration_variance_band_possessions"]=={"baja":5415,"media":3532,"alta":1140,"muyalta":370}
    g={x["share_group"]:x for x in D["by_share_group"]}
    assert sum(x["passes"] for x in g.values())==68515
    assert [g[k]["joint_entropy_bits"] for k in ("baja","media","alta","muyalta")]==[5.238,5.213,5.266,5.364]
    assert g["media"]["complete_pct"]==0.8604 and g["muyalta"]["complete_pct"]==0.7643
    assert g["alta"]["shot_possession_pct"]==0.1939 and g["baja"]["single_pass_share"]==0.3186
    assert D["contrasts"][0]["muyalta_menos_baja"]==0.126
    assert D["no_single_groups"][0]["joint_entropy_bits"]==5.2
    assert D["longposs_only"][3]["joint_entropy_bits"]==5.365
    assert D["correlations"][0]["r"]==0.957
    print("OK test_wc2022_pass_entropy_possession_duration_variance")
if __name__=="__main__": main()
