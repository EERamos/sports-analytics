#!/usr/bin/env python3
"""Tests pieza 352: entropía por longitud máxima (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_length_max.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["total_passes"]==68515 and m["possessions_with_pass"]==10457
    assert m["single_pass_possessions"]==1725 and m["median_of_maxes"]==38.2
    assert m["max_band_possessions"]=={"baja":2295,"media":3348,"alta":2349,"muyalta":2465}
    g={x["share_group"]:x for x in D["by_share_group"]}
    assert sum(x["passes"] for x in g.values())==68515
    assert [g[k]["joint_entropy_bits"] for k in ("baja","media","alta","muyalta")]==[4.545,5.067,5.298,5.467]
    assert g["muyalta"]["shot_possession_pct"]==0.0876 and g["media"]["shot_possession_pct"]==0.1476
    assert g["muyalta"]["complete_pct"]==0.783
    assert D["contrasts"][0]["muyalta_menos_baja"]==0.922
    assert D["fine_bands"][4]["joint_entropy_bits"]==5.526
    assert D["no_single_groups"][0]["joint_entropy_bits"]==4.552
    assert D["correlations"][0]["r"]==0.923
    print("OK test_wc2022_pass_entropy_possession_length_max")
if __name__=="__main__": main()
