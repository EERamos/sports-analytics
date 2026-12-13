#!/usr/bin/env python3
"""Tests pieza 380: entropía por curtosis de longitud (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_length_kurtosis.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["total_passes"]==68515 and m["possessions_with_pass"]==10457
    assert m["single_pass_possessions"]==1725 and m["median_of_kurtoses"]==-0.75
    assert m["kurtosis_band_possessions"]=={"baja":4405,"media":2250,"alta":2745,"muyalta":1057}
    g={x["share_group"]:x for x in D["by_share_group"]}
    assert sum(x["passes"] for x in g.values())==68515
    assert [g[k]["joint_entropy_bits"] for k in ("baja","media","alta","muyalta")]==[5.256,5.222,5.289,5.206]
    assert g["baja"]["complete_pct"]==0.7623 and g["muyalta"]["complete_pct"]==0.8779
    assert g["muyalta"]["shot_possession_pct"]==0.1419 and g["alta"]["single_pass_share"]==0.6284
    assert D["contrasts"][0]["muyalta_menos_baja"]==-0.05
    assert D["no_single_groups"][2]["joint_entropy_bits"]==5.224
    assert D["longposs_only"][0]["joint_entropy_bits"]==5.253
    assert D["correlations"][0]["r"]==-0.143
    print("OK test_wc2022_pass_entropy_possession_length_kurtosis")
if __name__=="__main__": main()
