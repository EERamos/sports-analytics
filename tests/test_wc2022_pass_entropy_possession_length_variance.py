#!/usr/bin/env python3
"""Tests pieza 340: entropía por varianza de longitud (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_length_variance.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["total_passes"]==68515 and m["possessions_with_pass"]==10457
    assert m["single_pass_possessions"]==1725 and m["variance_median"]==76.78
    assert m["variance_band_possessions"]=={"baja":3039,"media":2120,"alta":2123,"muyalta":3175}
    g={x["share_group"]:x for x in D["by_share_group"]}
    assert sum(x["passes"] for x in g.values())==68515
    assert [g[k]["joint_entropy_bits"] for k in ("baja","media","alta","muyalta")]==[4.924,5.012,5.2,5.448]
    assert g["alta"]["shot_possession_pct"]==0.1521 and g["muyalta"]["complete_pct"]==0.7746
    assert D["contrasts"][0]["muyalta_menos_baja"]==0.524
    assert D["fine_bands"][4]["joint_entropy_bits"]==5.515
    assert D["no_single_groups"][0]["joint_entropy_bits"]==4.652
    assert D["correlations"][0]["r"]==0.943
    print("OK test_wc2022_pass_entropy_possession_length_variance")
if __name__=="__main__": main()
