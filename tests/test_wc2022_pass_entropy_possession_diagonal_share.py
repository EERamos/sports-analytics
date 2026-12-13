#!/usr/bin/env python3
"""Tests pieza 324: entropía por cuota diagonal (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_diagonal_share.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["total_passes"]==68515 and m["possessions_with_pass"]==10457
    assert m["diagonal_passes"]==21145 and m["forward_diagonal_passes"]==13349
    assert m["narrow_diagonal_passes"]==7080 and m["share_median"]==0.2727
    assert m["share_band_possessions"]=={"baja":3437,"media":2077,"alta":2382,"muyalta":2561}
    g={x["share_group"]:x for x in D["by_share_group"]}
    assert sum(x["passes"] for x in g.values())==68515
    assert g["baja"]["joint_entropy_bits"]==5.249 and g["media"]["joint_entropy_bits"]==5.207
    assert g["alta"]["joint_entropy_bits"]==5.231 and g["muyalta"]["joint_entropy_bits"]==5.295
    assert g["muyalta"]["complete_pct"]==0.8035 and g["alta"]["shot_possession_pct"]==0.131
    assert D["contrasts"][0]["muyalta_menos_alta"]==0.064
    assert len(D["fine_bands"])==5 and D["fine_bands"][4]["joint_entropy_bits"]==5.297
    assert D["strict_groups"][3]["joint_entropy_bits"]==5.181
    assert D["long_only"][3]["joint_entropy_bits"]==5.261
    print("OK test_wc2022_pass_entropy_possession_diagonal_share")
if __name__=="__main__": main()
