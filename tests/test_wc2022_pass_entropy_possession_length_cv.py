#!/usr/bin/env python3
"""Tests pieza 372: entropía por CV de longitud (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_length_cv.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["total_passes"]==68515 and m["possessions_with_pass"]==10457
    assert m["single_pass_possessions"]==1725 and m["median_of_cvs"]==0.457
    assert m["cv_band_possessions"]=={"baja":4284,"media":4772,"alta":1299,"muyalta":102}
    g={x["share_group"]:x for x in D["by_share_group"]}
    assert sum(x["passes"] for x in g.values())==68515
    assert [g[k]["joint_entropy_bits"] for k in ("baja","media","alta","muyalta")]==[5.196,5.252,5.261,4.938]
    assert g["media"]["complete_pct"]==0.8431 and g["muyalta"]["complete_pct"]==0.6328
    assert g["media"]["shot_possession_pct"]==0.1245 and g["baja"]["single_pass_share"]==0.4027
    assert D["contrasts"][0]["muyalta_menos_alta"]==-0.323
    assert D["fine_bands"][2]["joint_entropy_bits"]==5.285 and D["fine_bands"][4]["joint_entropy_bits"]==4.938
    assert D["no_single_groups"][0]["joint_entropy_bits"]==5.12
    assert D["correlations"][0]["r"]==-0.405
    print("OK test_wc2022_pass_entropy_possession_length_cv")
if __name__=="__main__": main()
