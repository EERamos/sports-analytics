#!/usr/bin/env python3
"""Tests pieza 320: entropía por cuota lateral (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_lateral_share.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["total_passes"]==68515 and m["possessions_with_pass"]==10457
    assert m["lateral_passes"]==36532 and m["exact_lateral_passes"]==608
    assert m["forward_passes"]==42102 and m["backward_passes"]==25805
    assert m["share_band_possessions"]=={"baja":2128,"media":1406,"alta":2571,"muyalta":4352}
    assert m["share_median"]==0.5 and m["share_full_possessions"]==1169
    g={x["share_group"]:x for x in D["by_share_group"]}
    assert sum(x["passes"] for x in g.values())==68515
    assert g["baja"]["joint_entropy_bits"]==5.066 and g["media"]["joint_entropy_bits"]==5.177
    assert g["alta"]["joint_entropy_bits"]==5.231 and g["muyalta"]["joint_entropy_bits"]==5.221
    assert g["muyalta"]["complete_pct"]==0.8656 and g["muyalta"]["shot_possession_pct"]==0.1567
    assert g["baja"]["shot_possession_pct"]==0.0456
    assert D["contrasts"][0]["muyalta_menos_alta"]==-0.01
    assert len(D["fine_bands"])==5 and D["fine_bands"][0]["joint_entropy_bits"]==4.967
    assert D["strict_groups"][3]["joint_entropy_bits"]==5.274
    assert D["first_pass_only"][2]["joint_entropy_bits"]==5.012
    print("OK test_wc2022_pass_entropy_possession_lateral_share")
if __name__=="__main__": main()
