#!/usr/bin/env python3
"""Tests pieza 368: entropía por desviación estándar de longitud (JSON, sin red)."""
import json
from pathlib import Path
D=json.loads((Path(__file__).resolve().parents[1]/"docs/data/wc2022_pass_entropy_possession_length_std.json").read_text(encoding="utf-8"))
def main():
    m=D["meta"]
    assert m["total_passes"]==68515 and m["possessions_with_pass"]==10457
    assert m["single_pass_possessions"]==1725 and m["median_of_sds"]==8.76
    assert m["sd_band_possessions"]=={"baja":3039,"media":2337,"alta":2254,"muyalta":2827}
    g={x["share_group"]:x for x in D["by_share_group"]}
    assert sum(x["passes"] for x in g.values())==68515
    assert [g[k]["joint_entropy_bits"] for k in ("baja","media","alta","muyalta")]==[4.924,5.02,5.224,5.468]
    assert g["media"]["complete_pct"]==0.8758 and g["muyalta"]["complete_pct"]==0.7663
    assert g["alta"]["shot_possession_pct"]==0.15 and g["baja"]["single_pass_share"]==0.5676
    assert D["contrasts"][0]["muyalta_menos_baja"]==0.544
    assert D["fine_bands"][1]["joint_entropy_bits"]==4.838 and D["fine_bands"][4]["joint_entropy_bits"]==5.468
    assert D["no_single_groups"][0]["joint_entropy_bits"]==4.652
    assert D["correlations"][0]["r"]==0.916
    print("OK test_wc2022_pass_entropy_possession_length_std")
if __name__=="__main__": main()
