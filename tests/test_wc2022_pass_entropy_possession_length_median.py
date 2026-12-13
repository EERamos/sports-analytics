#!/usr/bin/env python3
"""Tests pieza 348: entropía por longitud mediana (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_length_median.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["total_passes"]==68515 and m["possessions_with_pass"]==10457
    assert m["single_pass_possessions"]==1725 and m["median_of_medians"]==18.63
    assert m["median_band_possessions"]=={"baja":1951,"media":2899,"alta":2748,"muyalta":2859}
    g={x["share_group"]:x for x in D["by_share_group"]}
    assert sum(x["passes"] for x in g.values())==68515
    assert [g[k]["joint_entropy_bits"] for k in ("baja","media","alta","muyalta")]==[4.718,5.124,5.304,5.593]
    assert g["muyalta"]["complete_pct"]==0.6569 and g["media"]["complete_pct"]==0.8629
    assert D["contrasts"][0]["muyalta_menos_baja"]==0.875
    assert D["fine_bands"][4]["joint_entropy_bits"]==5.6
    assert D["no_single_groups"][0]["joint_entropy_bits"]==4.733
    assert D["correlations"][0]["r"]==0.884
    print("OK test_wc2022_pass_entropy_possession_length_median")
if __name__=="__main__": main()
