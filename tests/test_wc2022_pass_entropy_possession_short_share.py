#!/usr/bin/env python3
"""Tests pieza 332: entropía por cuota corta (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_short_share.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["total_passes"]==68515 and m["possessions_with_pass"]==10457
    assert m["short_passes"]==12598 and m["forward_short_passes"]==7111
    assert m["short8_passes"]==7463 and m["share_median"]==0.1111
    assert m["share_band_possessions"]=={"baja":6411,"media":2222,"alta":463,"muyalta":1361}
    g={x["share_group"]:x for x in D["by_share_group"]}
    assert sum(x["passes"] for x in g.values())==68515
    assert g["baja"]["joint_entropy_bits"]==5.345 and g["media"]["joint_entropy_bits"]==5.162
    assert g["alta"]["joint_entropy_bits"]==4.994 and g["muyalta"]["joint_entropy_bits"]==4.502
    assert g["muyalta"]["complete_pct"]==0.7393 and g["alta"]["shot_possession_pct"]==0.1641
    assert D["contrasts"][0]["muyalta_menos_baja"]==-0.843
    assert len(D["fine_bands"])==5 and D["fine_bands"][0]["joint_entropy_bits"]==5.365
    assert D["strict_groups"][3]["joint_entropy_bits"]==4.3
    assert D["longposs_only"][3]["joint_entropy_bits"]==4.556
    assert D["correlations"][0]["r"]==-0.977
    print("OK test_wc2022_pass_entropy_possession_short_share")
if __name__=="__main__": main()
