#!/usr/bin/env python3
"""Tests pieza 388: entropía por intervalo medio (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_interval_mean.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["total_passes"]==68515 and m["possessions_with_pass"]==10457
    assert m["single_pass_possessions"]==1725 and m["zero_interval_mean_possessions"]==1725
    assert m["median_of_interval_means"]==2.849
    assert m["interval_mean_band_possessions"]=={"baja":2902,"media":2922,"alta":3026,"muyalta":1607}
    g={x["share_group"]:x for x in D["by_share_group"]}
    assert sum(x["passes"] for x in g.values())==68515
    assert [g[k]["joint_entropy_bits"] for k in ("baja","media","alta","muyalta")]==[4.92,5.151,5.275,5.447]
    assert g["alta"]["complete_pct"]==0.8548 and g["muyalta"]["complete_pct"]==0.7603
    assert g["muyalta"]["shot_possession_pct"]==0.1543 and g["baja"]["single_pass_share"]==0.5944
    assert D["contrasts"][0]["muyalta_menos_alta"]==0.172
    assert D["no_single_groups"][0]["joint_entropy_bits"]==4.657
    assert D["longposs_only"][3]["joint_entropy_bits"]==5.435
    assert D["correlations"][3]["r"]==0.946
    print("OK test_wc2022_pass_entropy_possession_interval_mean")
if __name__=="__main__": main()
