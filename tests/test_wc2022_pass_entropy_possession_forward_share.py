#!/usr/bin/env python3
"""Tests pieza 316: entropía por cuota hacia adelante (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_forward_share.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["total_passes"]==68515 and m["possessions_with_pass"]==10457
    assert m["forward_passes"]==42102 and m["backward_passes"]==25805 and m["lateral_passes"]==608
    assert m["forward_passes"]+m["backward_passes"]+m["lateral_passes"]==68515
    assert m["share_band_possessions"]=={"baja":1645,"media":3282,"alta":2126,"muyalta":3404}
    assert m["share_median"]==0.6667 and m["share_full_possessions"]==2792
    g={x["share_group"]:x for x in D["by_share_group"]}
    assert sum(x["passes"] for x in g.values())==68515
    assert g["baja"]["joint_entropy_bits"]==5.174 and g["media"]["joint_entropy_bits"]==5.211
    assert g["alta"]["joint_entropy_bits"]==5.256 and g["muyalta"]["joint_entropy_bits"]==5.195
    assert g["muyalta"]["complete_pct"]==0.6398 and g["baja"]["shot_possession_pct"]==0.1526
    assert D["contrasts"][0]["muyalta_menos_alta"]==-0.061
    assert len(D["fine_bands"])==5 and D["fine_bands"][4]["joint_entropy_bits"]==5.13
    assert D["strict_groups"][2]["joint_entropy_bits"]==5.307
    assert D["first_pass_only"][3]["joint_entropy_bits"]==5.058
    print("OK test_wc2022_pass_entropy_possession_forward_share")
if __name__=="__main__": main()
