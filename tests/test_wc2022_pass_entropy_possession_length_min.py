#!/usr/bin/env python3
"""Tests pieza 356: entropía por longitud mínima (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_length_min.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["total_passes"]==68515 and m["possessions_with_pass"]==10457
    assert m["single_pass_possessions"]==1725 and m["median_of_mins"]==9.04
    assert m["min_band_possessions"]=={"baja":2732,"media":2468,"alta":2646,"muyalta":2611}
    g={x["share_group"]:x for x in D["by_share_group"]}
    assert sum(x["passes"] for x in g.values())==68515
    assert [g[k]["joint_entropy_bits"] for k in ("baja","media","alta","muyalta")]==[5.106,5.197,5.309,5.525]
    assert g["muyalta"]["complete_pct"]==0.6112 and g["media"]["complete_pct"]==0.8583
    assert g["muyalta"]["single_pass_share"]==0.5282
    assert D["contrasts"][0]["muyalta_menos_baja"]==0.419
    assert D["fine_bands"][4]["joint_entropy_bits"]==5.454
    assert D["no_single_groups"][3]["joint_entropy_bits"]==5.569
    assert D["correlations"][0]["r"]==0.899
    print("OK test_wc2022_pass_entropy_possession_length_min")
if __name__=="__main__": main()
