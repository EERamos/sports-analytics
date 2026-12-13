#!/usr/bin/env python3
"""Tests pieza 312: entropía por cuota hacia atrás (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_backward_share.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["total_passes"]==68515 and D["meta"]["possessions_with_pass"]==10457
    assert D["meta"]["backward_passes"]==25805 and D["meta"]["strict_backward_passes"]==17823
    assert D["meta"]["share_band_possessions"]=={"0":2867,"baja":1290,"media":2464,"alta":3836}
    g={x["share_group"]:x for x in D["by_share_group"]}
    assert sum(x["passes"] for x in g.values())==68515
    assert g["0"]["joint_entropy_bits"]==5.104 and g["baja"]["joint_entropy_bits"]==5.245
    assert g["media"]["joint_entropy_bits"]==5.234 and g["alta"]["joint_entropy_bits"]==5.2
    assert g["alta"]["shot_possession_pct"]==0.1431 and g["0"]["complete_pct"]==0.5809
    c=D["contrasts"][0]
    assert c["baja_menos_cero"]==0.141 and c["alta_menos_cero"]==0.096
    assert len(D["fine_bands"])==5 and len(D["strict_groups"])==4 and len(D["long_only"])==4
    assert D["fine_bands"][2]["joint_entropy_bits"]==5.259
    assert D["strict_groups"][3]["joint_entropy_bits"]==5.269
    print("OK test_wc2022_pass_entropy_possession_backward_share")
if __name__=="__main__": main()
