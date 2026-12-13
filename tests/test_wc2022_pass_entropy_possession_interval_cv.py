#!/usr/bin/env python3
"""Tests pieza 416: entropía por CV del intervalo (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_interval_cv.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["total_passes"]==68515 and m["possessions_with_pass"]==10457
    assert m["single_pass_possessions"]==1725 and m["zero_interval_cv_possessions"]==3060
    assert m["median_of_interval_cvs"]==0.344 and m["interval_cv_p75"]==0.513
    assert m["interval_cv_band_possessions"]=={"baja":4268,"media":3363,"alta":2410,"muyalta":416}
    g={x["share_group"]:x for x in D["by_share_group"]}
    assert sum(x["passes"] for x in g.values())==68515
    assert [g[k]["joint_entropy_bits"] for k in ("baja","media","alta","muyalta")]==[5.28,5.26,5.177,5.256]
    assert g["alta"]["complete_pct"]==0.8567 and g["muyalta"]["shot_possession_pct"]==0.1611
    assert g["baja"]["shot_possession_pct"]==0.0991
    assert D["no_single_groups"][0]["joint_entropy_bits"]==5.259
    assert D["longposs_only"][3]["joint_entropy_bits"]==5.261
    assert D["correlations"][0]["r"]==0.219
    print("OK test_wc2022_pass_entropy_possession_interval_cv")
if __name__=="__main__": main()
