#!/usr/bin/env python3
"""Tests pieza 308: entropía por tasa de switches (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_switch_rate.json").read_text(encoding="utf-8"))
def main():
    assert D["meta"]["total_passes"]==68515 and D["meta"]["possessions_with_pass"]==10457
    assert D["meta"]["strict_switch_passes"]==1940
    assert D["meta"]["rate_band_possessions"]=={"0":8803,"baja":719,"media":575,"alta":360}
    g={x["rate_group"]:x for x in D["by_rate_group"]}
    assert sum(x["passes"] for x in g.values())==68515
    assert g["0"]["joint_entropy_bits"]==5.141 and g["baja"]["joint_entropy_bits"]==5.23
    assert g["media"]["joint_entropy_bits"]==5.39 and g["alta"]["joint_entropy_bits"]==5.447
    assert g["alta"]["shot_possession_pct"]==0.0722 and g["baja"]["shot_possession_pct"]==0.1739
    c=D["contrasts"][0]
    assert c["alta_menos_cero"]==0.306 and c["baja_menos_cero"]==0.089
    assert len(D["fine_bands"])==5 and len(D["dy30_groups"])==4 and len(D["long_only"])==4
    assert D["fine_bands"][1]["joint_entropy_bits"]==5.113
    print("OK test_wc2022_pass_entropy_possession_switch_rate")
if __name__=="__main__": main()
