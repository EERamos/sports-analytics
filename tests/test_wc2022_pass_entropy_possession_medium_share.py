#!/usr/bin/env python3
"""Tests pieza 336: entropía por cuota media (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_medium_share.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["total_passes"]==68515 and m["possessions_with_pass"]==10457
    assert m["medium_passes"]==43143 and m["forward_medium_passes"]==25405
    assert m["narrow_medium_passes"]==31027 and m["share_median"]==0.6
    assert m["share_band_possessions"]=={"baja":2500,"media":2118,"alta":2748,"muyalta":3091}
    g={x["share_group"]:x for x in D["by_share_group"]}
    assert sum(x["passes"] for x in g.values())==68515
    assert g["baja"]["joint_entropy_bits"]==5.277 and g["media"]["joint_entropy_bits"]==5.309
    assert g["alta"]["joint_entropy_bits"]==5.229 and g["muyalta"]["joint_entropy_bits"]==5.135
    assert g["baja"]["complete_pct"]==0.6195 and g["alta"]["shot_possession_pct"]==0.1285
    assert D["contrasts"][0]["muyalta_menos_baja"]==-0.142
    assert len(D["fine_bands"])==5 and D["fine_bands"][2]["joint_entropy_bits"]==5.294
    assert D["strict_groups"][3]["joint_entropy_bits"]==5.085
    assert D["longposs_only"][1]["joint_entropy_bits"]==5.296
    assert D["correlations"][0]["r"]==-0.546
    print("OK test_wc2022_pass_entropy_possession_medium_share")
if __name__=="__main__": main()
