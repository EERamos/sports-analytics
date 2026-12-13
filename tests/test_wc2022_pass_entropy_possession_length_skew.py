#!/usr/bin/env python3
"""Tests pieza 376: entropía por asimetría de longitud (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_length_skew.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["total_passes"]==68515 and m["possessions_with_pass"]==10457
    assert m["single_pass_possessions"]==1725 and m["median_of_skews"]==0.29
    assert m["skew_band_possessions"]=={"baja":1684,"media":4336,"alta":2205,"muyalta":2232}
    g={x["share_group"]:x for x in D["by_share_group"]}
    assert sum(x["passes"] for x in g.values())==68515
    assert [g[k]["joint_entropy_bits"] for k in ("baja","media","alta","muyalta")]==[5.171,5.276,5.252,5.242]
    assert g["baja"]["complete_pct"]==0.791 and g["muyalta"]["complete_pct"]==0.8567
    assert g["muyalta"]["shot_possession_pct"]==0.1313 and g["media"]["single_pass_share"]==0.3978
    assert D["contrasts"][0]["muyalta_menos_baja"]==0.071
    assert D["fine_bands"][1]["joint_entropy_bits"]==5.275 and D["fine_bands"][5]["complete_pct"]==0.8712
    assert D["no_single_groups"][1]["joint_entropy_bits"]==5.231
    assert D["correlations"][0]["r"]==0.142
    print("OK test_wc2022_pass_entropy_possession_length_skew")
if __name__=="__main__": main()
