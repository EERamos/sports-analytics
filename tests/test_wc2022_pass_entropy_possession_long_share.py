#!/usr/bin/env python3
"""Tests pieza 328: entropía por cuota larga (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_long_share.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["total_passes"]==68515 and m["possessions_with_pass"]==10457
    assert m["long_passes"]==12774 and m["forward_long_passes"]==9586
    assert m["long25_passes"]==18903 and m["share_median"]==0.1765
    assert m["share_band_possessions"]=={"baja":3318,"media":2533,"alta":2364,"muyalta":2242}
    g={x["share_group"]:x for x in D["by_share_group"]}
    assert sum(x["passes"] for x in g.values())==68515
    assert g["baja"]["joint_entropy_bits"]==4.752 and g["media"]["joint_entropy_bits"]==5.154
    assert g["alta"]["joint_entropy_bits"]==5.416 and g["muyalta"]["joint_entropy_bits"]==5.588
    assert g["muyalta"]["complete_pct"]==0.5972 and g["media"]["shot_possession_pct"]==0.1433
    assert D["contrasts"][0]["muyalta_menos_baja"]==0.836
    assert len(D["fine_bands"])==5 and D["fine_bands"][3]["joint_entropy_bits"]==5.512
    assert D["strict_groups"][3]["joint_entropy_bits"]==5.575
    assert D["long_only"][3]["joint_entropy_bits"]==5.611
    print("OK test_wc2022_pass_entropy_possession_long_share")
if __name__=="__main__": main()
