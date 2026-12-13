#!/usr/bin/env python3
"""Tests pieza 364: entropía por rango de longitud (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_length_range.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["total_passes"]==68515 and m["possessions_with_pass"]==10457
    assert m["single_pass_possessions"]==1725 and m["median_of_ranges"]==25.67
    assert m["range_band_possessions"]=={"baja":2733,"media":2361,"alta":2582,"muyalta":2781}
    g={x["share_group"]:x for x in D["by_share_group"]}
    assert sum(x["passes"] for x in g.values())==68515
    assert [g[k]["joint_entropy_bits"] for k in ("baja","media","alta","muyalta")]==[4.891,5.007,5.193,5.379]
    assert g["alta"]["complete_pct"]==0.8517 and g["muyalta"]["complete_pct"]==0.8201
    assert g["baja"]["single_pass_share"]==0.6312
    assert D["contrasts"][0]["muyalta_menos_baja"]==0.488
    assert D["fine_bands"][1]["joint_entropy_bits"]==4.706 and D["fine_bands"][4]["joint_entropy_bits"]==5.407
    assert D["no_single_groups"][0]["joint_entropy_bits"]==4.516
    assert D["correlations"][0]["r"]==0.853
    print("OK test_wc2022_pass_entropy_possession_length_range")
if __name__=="__main__": main()
