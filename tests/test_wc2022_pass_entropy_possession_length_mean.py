#!/usr/bin/env python3
"""Tests pieza 344: entropía por longitud media (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_length_mean.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["total_passes"]==68515 and m["possessions_with_pass"]==10457
    assert m["single_pass_possessions"]==1725 and m["mean_median"]==21.08
    assert m["mean_band_possessions"]=={"baja":1496,"media":2426,"alta":3179,"muyalta":3356}
    g={x["share_group"]:x for x in D["by_share_group"]}
    assert sum(x["passes"] for x in g.values())==68515
    assert [g[k]["joint_entropy_bits"] for k in ("baja","media","alta","muyalta")]==[4.363,5.004,5.264,5.612]
    assert g["muyalta"]["complete_pct"]==0.6831 and g["media"]["complete_pct"]==0.8702
    assert D["contrasts"][0]["muyalta_menos_baja"]==1.249
    assert D["fine_bands"][4]["joint_entropy_bits"]==5.634
    assert D["no_single_groups"][0]["joint_entropy_bits"]==4.377
    assert D["correlations"][0]["r"]==0.914
    print("OK test_wc2022_pass_entropy_possession_length_mean")
if __name__=="__main__": main()
